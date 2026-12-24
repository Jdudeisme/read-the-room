"""RoomState layer review (FIELD-NOTES 2026-12-24): offline measurements of what
headcount, emotion and energy publish. Reads recordings and logs under `data/`
(gitignored); prints numbers only, writes nothing, starts no capture.

    python scripts/layer_review_survey.py frames data/sessions/X.frames.jsonl ...
    python scripts/layer_review_survey.py distance STEM [--music] [--start S --dur S] [--profile]
    python scripts/layer_review_survey.py buffer STEM [--dedup]
    python scripts/layer_review_survey.py emotion STEM
    python scripts/layer_review_survey.py pauses STEM[:END_S] ...   (M13-03)
    python scripts/layer_review_survey.py activity STEM ...
    python scripts/layer_review_survey.py mapper data/sessions/X.frames.jsonl ...

STEM names `data/captures/STEM.wav`. One take per process, each about a
minute or less, so takes can run side by side (ECAPA and wav2vec2 use 2 torch
threads each).

- **frames**: how often a published headcount is the estimator's *fallback*.
  `raw = max(len(passing), 1)`: when every cluster fails the min-mass floor,
  raw is 1 and fragmentation 1.0. Also each `energy_score` term's share of
  the energy variance.
- **distance**: median pairwise cosine distance between NON-overlapping
  certified segments in a 90 s buffer, each second embedded once. A candidate
  "alone or not" statistic, not a published value and not a threshold.
- **buffer**: the shipped segmenter, estimator and smoother on the engine's
  schedule (raw mic, playback off, `Config()` defaults, which equal JPad's
  `.env` for headcount), and how much distinct audio the buffer rests on.
  `--dedup` drops segments that mostly repeat audio already embedded.
- **emotion**: the model on the shipped 5 s window, on its certified speech
  only, and on 2.5 s of speech with and without 2.5 s of the take's own
  non-speech in front.
- **pauses** (M13-03): how much V/A depends on the pauses in the window. Up to
  40 non-overlapping 5 s windows a take, each read as shipped and with only its
  certified speech. The two inputs are identical when nothing is paused, so the
  difference is fitted as slope x paused share, through the origin. Controls on
  8 passages: room tone added, the same speech with extra joins, and half the
  length. RULE, fixed 2026-12-24 before the first run: M13-03 gets a change plan
  only if (1) the mean of the takes' valence slopes is more than 2 standard
  errors from zero, (2) the mean valence shift from room tone is larger than
  from joins and from length, and (3) speech-only valence does not scatter more
  within a take than shipped, on the mean over takes. Otherwise the input stays.
- **activity**: `dsp.analyze` onset density on takes, and on white noise.
- **mapper**: recorded frames through the shipped Mapper: how long the
  standing recommendation sits in another rulebook cell, and what-if every
  fallback frame carried a confidence under the mapper's guard.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
from collections import Counter, deque
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

SR = 16_000
WIN, HOP = 5 * SR, 2 * SR  # Config() window_s / hop_s
CHUNK = 512  # Silero chunk
BUFFER_S = 90.0  # Config() headcount_buffer_s
FRESH_S = 5.0  # a headcount frame counts while its reading is this young


# -- pure helpers (tested in tests/test_layer_review_survey.py) ----------------


def is_fallback(frame: dict) -> bool:
    """No cluster passed the min-mass floor: raw_clusters 1 is the
    estimator's 'someone is here' default, not a counted voice."""
    return (frame.get("headcount_raw_clusters") == 1
            and (frame.get("headcount_fragmentation") or 0.0) >= 0.999)


def median_pair_distance(emb: np.ndarray) -> float:
    d = 1.0 - emb @ emb.T
    return float(np.median(d[np.triu_indices(len(emb), 1)]))


def mostly_new(spans, embedded_until: float, overlap_s: float) -> list[int]:
    """Indices of (start, end) spans that begin no more than `overlap_s`
    before the end of the audio already embedded."""
    return [i for i, (a, _) in enumerate(spans) if a >= embedded_until - overlap_s]


def distinct_seconds(spans) -> float:
    """Length of the union of (start, end) spans."""
    total, end = 0.0, -np.inf
    for a, b in sorted(map(tuple, spans)):
        total += max(0.0, b - max(a, end))
        end = max(end, b)
    return total


def unique_frames(path) -> list[dict]:
    """State frames by timestamp (the websocket replays history on connect)."""
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        d = json.loads(line)
        if "loudness_dbfs" in d:
            out[d["timestamp"]] = d
    return [out[t] for t in sorted(out)]


def slope_through_origin(x, y) -> tuple[float, float]:
    """(slope, standard error) of y = slope * x."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    sxx = float(x @ x)
    b = float(x @ y) / sxx
    r = y - b * x
    return b, float(np.sqrt(r @ r / (x.size - 1) / sxx))


def swap_pieces(x: np.ndarray, size: int) -> np.ndarray:
    """The same audio with each neighbouring pair of `size` pieces swapped:
    more joins, nothing added or removed."""
    p = [x[i:i + size] for i in range(0, x.size, size)]
    for i in range(0, len(p) - 1, 2):
        p[i], p[i + 1] = p[i + 1], p[i]
    return np.concatenate(p)


# -- shared loaders ------------------------------------------------------------


def _wav(stem: str) -> np.ndarray:
    from analyze_reference import read_wav

    return read_wav(ROOT / "data" / "captures" / f"{stem}.wav")


def _speech_chunks(x: np.ndarray, thr: float) -> np.ndarray:
    from sensing.vad import VadGate

    vad = VadGate(SR, 5.0, thr)
    vad.load()
    vad._probs = deque(maxlen=10**7)  # keep the whole take, not one window
    vad.feed(x)
    return np.array(vad._probs) >= thr


def _ecapa():
    from sensing.headcount import load_ecapa

    return load_ecapa("speechbrain/spkrec-ecapa-voxceleb", 2)


# -- subcommands -----------------------------------------------------------------


def cmd_frames(a) -> None:
    c01 = lambda v: min(1.0, max(0.0, v))  # noqa: E731
    for path in a.paths:
        frames = unique_frames(path)
        fresh = [f for f in frames if f.get("headcount_bucket")
                 and f["headcount_staleness_s"] <= FRESH_S]
        print(f"{Path(path).name}: {len(frames)} frames, {len(fresh)} with fresh headcount, "
              f"{sum(map(is_fallback, fresh)) / len(fresh):.2f} fallback")
        for b in Counter(f["headcount_bucket"] for f in fresh):
            g = [f for f in fresh if f["headcount_bucket"] == b]
            fb = [f["headcount_confidence"] for f in g if is_fallback(f)]
            print(f"  {b:5s} n={len(g):4d} fallback {len(fb) / len(g):.2f} confidence median "
                  f"{np.median([f['headcount_confidence'] for f in g]):.2f}"
                  + (f" (fallback {np.median(fb):.2f})" if fb else ""))
        # The four weighted terms of the score until M13-04 (frozen_scores.py),
        # which is what logs from before 2026-12-24 carry.
        terms = np.array([[.30 * c01((f["loudness_dbfs"] + 60) / 50),
                           .20 * c01(f["activity_density"] / 4),
                           .25 * c01(f["speech_ratio"]),
                           .25 * c01((f["arousal"] + 1) / 2)]
                          for f in frames if f["arousal"] is not None])
        e = terms.sum(axis=1)
        share = [np.cov(terms[:, i], e)[0, 1] / e.var(ddof=1) for i in range(4)]
        print("  energy variance share: loudness {:.2f} activity {:.2f} speech {:.2f} arousal {:.2f}".format(*share))


def cmd_distance(a) -> None:
    from sensing import aec
    from sensing.headcount import speech_segments

    x, thr, locked_at = _wav(a.stem), 0.5, 0
    if a.music:  # what the engine analyses with cancellation on
        from analyze_reference import read_wav

        res = aec.cancel(x, read_wav(ROOT / "data" / "captures" / f"{a.stem}.ref.wav"))
        x, thr = res.clean, 0.75
        locked_at = int(res.relocks[0] * SR) if res.relocks else 0
    if a.dur:
        x = x[int(a.start * SR):int((a.start + a.dur) * SR)]
    mask = _speech_chunks(x, thr)
    x = x[: mask.size * CHUNK]
    mask[: locked_at // CHUNK] = False
    cut = dict(overlap=0.0, max_segments=10**6)
    segs = speech_segments(x, mask, SR, **cut)
    at = np.array([p[0] / SR for p in speech_segments(np.arange(x.size), mask, SR, **cut)])
    level = np.array([10 * np.log10(np.mean(s**2) + 1e-12) for s in segs])
    embed = _ecapa()
    emb = np.vstack([embed(segs[i:i + 8]) for i in range(0, len(segs), 8)])
    rows = []
    for t in np.arange(at.min() + 60, at.max() + 1, 10):
        i = np.flatnonzero((at <= t) & (at > t - BUFFER_S))
        if i.size >= 10:
            rows.append((a.start + t, median_pair_distance(emb[i]), float(np.median(level[i]))))
    d = np.array(rows)
    print(f"{a.stem}{' +music' if a.music else ''}{f' @{a.start:.0f}s' if a.dur else ''}: {len(segs)} segments, "
          f"{len(d)} buffers, distance min {d[:, 1].min():.2f} median {np.median(d[:, 1]):.2f} max {d[:, 1].max():.2f}")
    if a.profile:
        for t, v, lv in rows[::3]:
            print(f"  buffer ending {t:6.0f} s  distance {v:.2f}  speech level {lv:.0f} dBFS")


def cmd_buffer(a) -> None:
    from sensing import dsp
    from sensing.headcount import BucketSmoother, HeadcountEstimator, speech_segments
    from sensing.vad import VadGate

    x, embed = _wav(a.stem), _ecapa()
    vad = VadGate(SR, 5.0, 0.5)
    vad.load()
    est, smooth, rows, spans, fed, until = HeadcountEstimator(), BucketSmoother(), [], [], 0, -1e9
    for start in range(0, x.size - WIN + 1, HOP):
        end = start + WIN
        t = end / SR
        vad.feed(x[fed:end])
        fed = end
        ratio = vad.speech_ratio(0.5)
        if ratio < 0.2:
            continue
        mask = vad.speech_mask(0.5)
        segs = speech_segments(x[start:end], mask, SR)
        pos = [(p[0] / SR, (p[-1] + 1) / SR) for p in speech_segments(np.arange(start, end), mask, SR)]
        if a.dedup and pos:
            keep = mostly_new(pos, until, 0.625)  # the segmenter's own 50 % overlap
            until = max(b for _, b in pos)
            segs, pos = [segs[i] for i in keep], [pos[i] for i in keep]
        if segs:
            est.add(embed(segs), [s.size / SR for s in segs], t)
            spans += [(t, *p) for p in pos]
        r = est.estimate(ratio, dsp.analyze(x[start:end], SR).rms_dbfs)
        if r is not None:
            rows.append((t, smooth.update(r.log2_count, t).value, r, len(est._times)))
    late = [r for r in rows if r[0] >= 60]
    last = [(p, q) for t, p, q in spans if t >= rows[-1][0] - BUFFER_S]
    fallback = [r[2].raw_clusters == 1 and r[2].fragmentation >= 0.999 for r in late]
    print(f"{a.stem}{' dedup' if a.dedup else ''}: buckets {dict(Counter(r[1] for r in rows))}; from 60 s: "
          f"fallback {np.mean(fallback):.2f}, fragmentation median {np.median([r[2].fragmentation for r in late]):.2f}, "
          f"confidence median {np.median([r[2].confidence for r in late]):.2f}, "
          f"at the 200 cap {np.mean([r[3] >= est.buffer_cap for r in late]):.2f}; last 90 s credits "
          f"{sum(q - p for p, q in last):.0f} s from {distinct_seconds(last):.0f} s of distinct audio")


def cmd_emotion(a) -> None:
    from sensing.config import Config
    from sensing.emotion import load_model

    x = _wav(a.stem)
    mask = _speech_chunks(x, 0.5)
    speech = np.repeat(mask, CHUNK)
    x = x[: speech.size]
    _, _, infer = load_model(Config().emotion_model, 2)
    full, only = [], []
    for s in np.linspace(0, x.size - WIN, 16).astype(int):
        w, k = x[s:s + WIN], speech[s:s + WIN]
        if k.mean() >= 0.2 and k.sum() >= SR:
            full.append(infer(w))
            only.append(infer(w[k]))
    full, only = np.array(full), np.array(only)
    print(f"{a.stem}: {len(full)} windows, median V/A shipped {np.median(full[:, 0]):+.2f}/{np.median(full[:, 1]):+.2f}, "
          f"speech only {np.median(only[:, 0]):+.2f}/{np.median(only[:, 1]):+.2f}, "
          f"mean difference {(full - only)[:, 0].mean():+.3f}/{(full - only)[:, 1].mean():+.3f}")
    said, rest, h = x[speech], x[~speech], int(2.5 * SR)
    if rest.size >= h:
        shift = []
        for s in np.linspace(0, said.size - h, 8).astype(int):
            talk = said[s:s + h]
            shift.append(np.subtract(infer(np.concatenate((rest[:h], talk))), infer(talk)))
        shift = np.array(shift)
        print("  2.5 s of room tone in front of 2.5 s of speech shifts V/A "
              f"{shift[:, 0].mean():+.3f}/{shift[:, 1].mean():+.3f} (sd {shift[:, 0].std():.3f}/{shift[:, 1].std():.3f}, n=8)")


def cmd_pauses(a) -> None:
    from mapping.config import MappingConfig
    from sensing.config import Config
    from sensing.emotion import load_model

    _, _, infer = load_model(Config().emotion_model, 2)
    c = MappingConfig()
    edges = np.array([[c.valence_low, c.valence_high], [c.arousal_low, c.arousal_high]])
    for spec in a.stems:
        stem, _, end = spec.partition(":")
        x = _wav(stem)
        if end:
            x = x[: int(float(end) * SR)]
        speech = np.repeat(_speech_chunks(x, 0.5), CHUNK)
        x = x[: speech.size]
        starts = np.arange(0, x.size - WIN + 1, WIN)
        starts = [s for s in starts if speech[s:s + WIN].mean() >= 0.2]  # the engine's gate
        starts = [starts[i] for i in np.unique(np.linspace(0, len(starts) - 1, 40).astype(int))]
        paused = np.array([1 - speech[s:s + WIN].mean() for s in starts])
        full = np.array([infer(x[s:s + WIN]) for s in starts])
        only = np.array([infer(x[s:s + WIN][speech[s:s + WIN]]) for s in starts])
        band = lambda r: np.stack([np.digitize(r[:, i], edges[i]) for i in (0, 1)], 1)  # noqa: E731
        fit = [slope_through_origin(paused, (full - only)[:, i]) for i in (0, 1)]
        said, tone, h = x[speech], x[~speech], int(2.5 * SR)
        ctl = []
        for s in np.linspace(0, said.size - 2 * h, 8).astype(int):
            talk = said[s:s + h]
            base = np.array(infer(talk))
            ctl.append([infer(np.concatenate((tone[:h], talk))) - base if tone.size >= h else (np.nan, np.nan),
                        infer(swap_pieces(talk, SR // 2)) - base,
                        infer(said[s:s + 2 * h]) - base])
        ctl = np.array(ctl)
        print(json.dumps({
            "take": stem, "n": len(starts), "paused": np.percentile(paused, [10, 50, 90]).round(3).tolist(),
            "slope_v": np.round(fit[0], 4).tolist(), "slope_a": np.round(fit[1], 4).tolist(),
            "diff": (full - only).mean(0).round(4).tolist(),
            "median_full": np.median(full, 0).round(3).tolist(), "median_only": np.median(only, 0).round(3).tolist(),
            "sd_full": full.std(0, ddof=1).round(4).tolist(), "sd_only": only.std(0, ddof=1).round(4).tolist(),
            "band_changed": (band(full) != band(only)).mean(0).round(3).tolist(),
            **{f"{k}_{m}": getattr(ctl[:, i], m)(axis=0).round(4).tolist()
               for i, k in enumerate(("tone", "joins", "length")) for m in ("mean", "std")},
        }), flush=True)


def cmd_activity(a) -> None:
    from sensing import dsp

    noise = np.random.default_rng(0).standard_normal(100 * SR)
    for name, x in [("white noise -60 dBFS", 1e-3 * noise), ("white noise -20 dBFS", 0.1 * noise),
                    *((s, _wav(s)) for s in a.stems)]:
        v = [dsp.analyze(x[s:s + WIN].astype(np.float32), SR).onset_density
             for s in range(0, x.size - WIN + 1, HOP)]
        print(f"{name:26s} onsets/s median {np.median(v):.2f} sd {np.std(v):.2f}")


def cmd_mapper(a) -> None:
    from mapping.config import MappingConfig
    from mapping.mapper import GUARD_CELL, Mapper, band
    from sensing.state import HeadcountBucket, RoomState

    names = {f.name for f in dataclasses.fields(RoomState)}
    for path in a.paths:
        for what_if in (False, True):
            mapper, emitted, late, since, worst = Mapper(MappingConfig()), [], 0, None, 0.0
            for f in unique_frames(path):
                d = {k: v for k, v in f.items() if k in names}
                d["headcount_bucket"] = HeadcountBucket(d["headcount_bucket"]) if d["headcount_bucket"] else None
                if what_if and is_fallback(f):
                    d["headcount_confidence"] = 0.0
                s = RoomState(**d)
                r = mapper.update(s)
                if r is not None:
                    emitted.append(r)
                live, c = emitted[-1], mapper.config
                if mapper._guard_reason(s) or s.timestamp - live.timestamp < c.min_dwell_s:
                    since = None
                    continue
                cell = (s.headcount_bucket.value, band(s.valence, c.valence_low, c.valence_high),
                        band(s.arousal, c.arousal_low, c.arousal_high))
                if cell == live.matched_cell:
                    since = None
                    continue
                late += 1
                since = since or s.timestamp
                worst = max(worst, s.timestamp - since)
            guards = Counter(r.matched_cell[1] for r in emitted if r.matched_cell[0] == GUARD_CELL)
            print(f"{Path(path).name} {'what-if' if what_if else 'shipped'}: {len(emitted)} emissions, "
                  f"{len(emitted) - sum(guards.values())} from the rulebook, guards {dict(guards)}; "
                  f"{late} frames in another cell, longest {worst:.0f} s")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(required=True)
    for name, fn, multi in (("frames", cmd_frames, "paths"), ("mapper", cmd_mapper, "paths"),
                            ("activity", cmd_activity, "stems"), ("pauses", cmd_pauses, "stems"), ("distance", cmd_distance, None),
                            ("buffer", cmd_buffer, None), ("emotion", cmd_emotion, None)):
        q = sub.add_parser(name)
        q.set_defaults(fn=fn)
        if multi:
            q.add_argument(multi, nargs="+")
        else:
            q.add_argument("stem")
        if name == "distance":
            q.add_argument("--music", action="store_true")
            q.add_argument("--profile", action="store_true")
            q.add_argument("--start", type=float, default=0.0)
            q.add_argument("--dur", type=float, default=0.0)
        if name == "buffer":
            q.add_argument("--dedup", action="store_true")
    a = p.parse_args()
    a.fn(a)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
