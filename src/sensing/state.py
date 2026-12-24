"""RoomState: the engine's single output contract, plus the smoothing/derivation
that turns raw per-window measurements into the published state.

Consumers (console now, dashboard in M2) depend only on this module's types.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from enum import Enum
from typing import Literal

Mood = Literal["excited", "tense", "chill", "flat"]
Trend = Literal["rising", "stable", "falling"]
# M13-01: did any voice cluster pass the headcount estimator's min-mass floor?
HeadcountBasis = Literal["counted", "fallback"]


class HeadcountBucket(str, Enum):
    """Occupancy buckets published by the headcount layer.

    M7 ladder: exact rungs 1/2/3/4 through the range where diarization-derived
    counting is validated, a 6 to keep log spacing near-uniform through the
    count->crowd blend zone, then powers of 2. No rungs at 5/7/9/10 — the
    sensor cannot resolve them (exact counting is validated to ~4), and
    unresolvable rungs would be labels wrong-call taps can never validate.

    Semantics by regime: up through ~8-16 the bucket is a diarization-derived
    count; above that it is an ordinal crowd-density estimate (denser room ->
    equal-or-higher bucket), never a census. `headcount_confidence` encodes
    which regime produced the value.
    """

    SOLO = "solo"  # 1
    PAIR = "pair"  # 2
    THREE = "3"  # M7: a true trio previously sat on the pair/4 boundary
    FOUR = "4"
    SIX = "6"  # M7: ~geometric mean of 4 and 8; keeps rung spacing uniform
    EIGHT = "8"
    SIXTEEN = "16"
    THIRTY_TWO = "32"
    SIXTY_FOUR = "64"
    ONE_TWENTY_EIGHT = "128"
    TWO_FIFTY_SIX = "256"
    FIVE_TWELVE = "512"
    TEN_TWENTY_FOUR = "1024"
    CROWD = "crowd"  # anything beyond 1024


# Ordered ladder with nominal occupancies. CROWD sits past the end. Kept as a
# computed lookup (not per-bucket branching) so nothing in the codebase
# hard-codes a maximum countable size.
_LADDER_NOMINAL: tuple[int, ...] = (1, 2, 3, 4, 6, 8, 16, 32, 64, 128, 256, 512, 1024)
BUCKET_LADDER: tuple[HeadcountBucket, ...] = (
    HeadcountBucket.SOLO,
    HeadcountBucket.PAIR,
    HeadcountBucket.THREE,
    HeadcountBucket.FOUR,
    HeadcountBucket.SIX,
    HeadcountBucket.EIGHT,
    HeadcountBucket.SIXTEEN,
    HeadcountBucket.THIRTY_TWO,
    HeadcountBucket.SIXTY_FOUR,
    HeadcountBucket.ONE_TWENTY_EIGHT,
    HeadcountBucket.TWO_FIFTY_SIX,
    HeadcountBucket.FIVE_TWELVE,
    HeadcountBucket.TEN_TWENTY_FOUR,
)

# Upper boundary of each rung in log2 space: the midpoint to the next rung's
# log2 (i.e. the geometric midpoint in people — pair/3 splits at ~2.45 people,
# 4 vs 6 at ~4.9). The final boundary (log2(1024) + 0.5) preserves the
# pre-M7 CROWD cutover exactly.
_LADDER_UPPER_LOG2: tuple[float, ...] = tuple(
    (math.log2(a) + math.log2(b)) / 2.0
    for a, b in zip(_LADDER_NOMINAL, _LADDER_NOMINAL[1:])
) + (math.log2(_LADDER_NOMINAL[-1]) + 0.5,)


def bucket_from_log2(log2_estimate: float) -> HeadcountBucket:
    """Nearest ladder rung for a continuous log2 occupancy estimate.

    Rounding in log space means the boundary between buckets is the geometric
    midpoint (e.g. 4 vs 6 splits at ~4.9 people, 6 vs 8 at ~6.9). Estimates
    beyond the ladder collapse into CROWD.
    """
    x = max(0.0, log2_estimate)
    for bucket, upper in zip(BUCKET_LADDER, _LADDER_UPPER_LOG2):
        if x < upper:
            return bucket
    return HeadcountBucket.CROWD


@dataclass(frozen=True)
class RoomState:
    timestamp: float  # unix seconds, end of the analysis window

    # Continuous DSP layer (always present).
    loudness_dbfs: float  # EMA-smoothed RMS level
    activity_density: float  # onsets per second, EMA-smoothed
    spectral_balance: dict[str, float]  # {"low","mid","high"} energy fractions

    # VAD layer (always present).
    speech_ratio: float  # 0..1, fraction of window judged speech

    # Emotion layer (None until first speech-gated inference lands).
    valence: float | None  # -1..1
    arousal: float | None  # -1..1
    emotion_confidence: float | None  # 0..1 heuristic (speech ratio at inference)
    emotion_staleness_s: float | None  # age of the reading; grows between updates

    # Headcount layer (None until the first speech-gated estimate lands).
    # Mirrors the emotion trio: value + confidence + staleness.
    headcount_bucket: HeadcountBucket | None
    headcount_confidence: float | None  # 0..1; capped low in the crowd regime
    headcount_staleness_s: float | None  # seconds since last speech-certified update

    # Derived.
    energy: float  # 0..1 composite
    mood: Mood | None  # quadrant of (valence, arousal); None when emotion is absent/stale
    trend: Trend  # energy direction over the trend horizon

    # Playback awareness (M4): stamped from the hosted playback controller's
    # cached state, so every downstream artifact (annotations, overrides,
    # JSONL logs) tags evidence gathered while the system's own output was
    # audible — contaminated evidence stays separable offline forever.
    playback_active: bool = False
    playback_track_id: str | None = None

    # Observability (M5): the engine's rolling quiescent-window noise floor.
    # Contamination handling and the envelope advisory key on loudness
    # RELATIVE to this; publishing it makes those floor-relative terms
    # auditable from any frame (the seed was invisible during M4 part (d)).
    # None until the first quiescent window feeds the EMA.
    noise_floor_dbfs: float | None = None

    # Music-aware emotion (M6). While playback is active:
    # `emotion_music_dominance` is the spectral music-dominance weight of
    # the current window (None when playback is off), and
    # `emotion_correction` records what was subtracted from the raw
    # reading — {"valence", "arousal", "track_id", "refs"} — or None when
    # no correction applied (no signature yet, or dominance ~0). Raw is
    # always reconstructable: raw = published_instantaneous + correction.
    emotion_music_dominance: float | None = None
    emotion_correction: dict | None = None

    # Playback cancellation (M12-02): the mic stream this frame's
    # certification, emotion and headcount read. "raw", or "clean" (RTR's
    # own playback cancelled; sensing/audio.py CleanSource). Loudness,
    # activity, spectral balance and dominance are always raw (the clean
    # heartbeat is the clean_* fields, M12-04). Additive: a frame without
    # it is a raw frame.
    analysis_stream: str = "raw"
    # M12-06: which measure produced `emotion_music_dominance`: "spectral"
    # (the high-band share, sensing/music.py) or "reference" (the energy
    # fraction RTR's own playback explains, sensing/aec.py
    # reference_dominance; only while cancellation runs). None when there
    # is no dominance (playback off). Additive.
    emotion_dominance_source: str | None = None

    # Playback-clean heartbeat (M12-04): loudness, activity, spectral
    # balance, energy and trend measured on the clean stream, while
    # cancellation runs (analysis_stream == "clean"). The fields above stay
    # raw. clean_energy uses the same energy_score weights, the
    # frame's speech_ratio (already the clean certification) and arousal.
    # None when cancellation isn't running: nothing was cleaned (founder
    # D1, 2026-10-11). The mapper's energy fallback reads `clean_trend` when
    # present, `trend` otherwise (M12-05 Rule 2: SWITCH, FIELD-NOTES
    # 2026-11-20; docs/M12-04-MAPPER-SWITCH-PLAN.md). Additive, with
    # the corpus schema bumped (annotations v2, overrides v3).
    clean_loudness_dbfs: float | None = None
    clean_activity_density: float | None = None
    clean_spectral_balance: dict[str, float] | None = None
    clean_energy: float | None = None
    clean_trend: Trend | None = None

    # What the newest headcount estimate rests on (M13-01). "counted": at
    # least one voice cluster passed the min-mass floor. "fallback": none
    # did, so the estimate is the "someone is here" default of 1. That means
    # "couldn't count", not "one person" and not "several". On 2026-12-10,
    # four people, 73 % of fresh `solo` frames were this default, at 0.66
    # median confidence (FIELD-NOTES 2026-12-24). It describes one estimate,
    # while headcount_bucket is smoothed (tau 20 s, 3-update hold), so for a
    # few updates a `pair` can sit beside a fallback. A label only: the
    # bucket, the confidence and the mapper don't read it (founder D2,
    # 2026-12-24). None before the first reading. Additive, with the corpus
    # schema bumped (annotations v3, overrides v4).
    headcount_basis: HeadcountBasis | None = None

    def to_dict(self) -> dict:
        d = asdict(self)
        d["headcount_bucket"] = self.headcount_bucket.value if self.headcount_bucket else None
        return d


def mood_quadrant(valence: float, arousal: float) -> Mood:
    if arousal >= 0:
        return "excited" if valence >= 0 else "tense"
    return "chill" if valence >= 0 else "flat"


def energy_score(
    loudness_dbfs: float,
    speech_ratio: float,
    arousal: float | None,
) -> float:
    """Composite 0..1 room energy.

    Loudness maps -60..-10 dBFS onto 0..1. When no emotion reading is
    available the arousal term drops out and the remaining weights are
    renormalised, so energy stays comparable.

    Until 2026-12-24 onset activity had a 0.20 weight here (M13-04, founder
    D1). Its threshold adapts to each window, so it read white noise at 2.0
    onsets/s and four people talking at 1.6, lower than one reader. On the
    2026-11-20 takes, energy told the group from the reader at 0.526 with it
    (0.5 is chance) and 0.711 without, and two replacements did no better
    than dropping it (FIELD-NOTES 2026-12-24). The other weights are the
    original ones, renormalised; none was re-chosen. The frame still
    publishes `activity_density`.
    """
    loud = _clamp01((loudness_dbfs + 60.0) / 50.0)
    parts = [(0.30, loud), (0.25, _clamp01(speech_ratio))]
    if arousal is not None:
        parts.append((0.25, _clamp01((arousal + 1.0) / 2.0)))
    total_w = sum(w for w, _ in parts)
    return sum(w * v for w, v in parts) / total_w


def _clamp01(x: float) -> float:
    return min(1.0, max(0.0, x))


class Ema:
    """Exponential moving average with a time constant, robust to irregular ticks."""

    def __init__(self, tau_s: float):
        self.tau_s = tau_s
        self.value: float | None = None
        self._last_t: float | None = None

    def update(self, x: float, t: float) -> float:
        if self.value is None or self._last_t is None:
            self.value = x
        else:
            dt = max(1e-6, t - self._last_t)
            alpha = 1.0 - math.exp(-dt / self.tau_s)
            self.value += alpha * (x - self.value)
        self._last_t = t
        return self.value


class TrendTracker:
    """Least-squares slope of the energy score over a rolling horizon."""

    def __init__(self, horizon_s: float, slope_threshold_per_min: float):
        self.horizon_s = horizon_s
        self.slope_threshold = slope_threshold_per_min
        self._points: list[tuple[float, float]] = []  # (t, energy)

    def update(self, energy: float, t: float) -> Trend:
        self._points.append((t, energy))
        cutoff = t - self.horizon_s
        self._points = [p for p in self._points if p[0] >= cutoff]
        if len(self._points) < 5 or self._points[-1][0] - self._points[0][0] < 15.0:
            return "stable"
        ts = [p[0] for p in self._points]
        es = [p[1] for p in self._points]
        t_mean = sum(ts) / len(ts)
        e_mean = sum(es) / len(es)
        denom = sum((x - t_mean) ** 2 for x in ts)
        if denom == 0:
            return "stable"
        slope_per_s = sum((x - t_mean) * (y - e_mean) for x, y in zip(ts, es)) / denom
        slope_per_min = slope_per_s * 60.0
        if slope_per_min > self.slope_threshold:
            return "rising"
        if slope_per_min < -self.slope_threshold:
            return "falling"
        return "stable"
