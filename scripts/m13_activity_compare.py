"""M13-04: the activity term in `energy_score` against two replacements and
against having no such term. Protocol and rule: `docs/M13-04-PLAN.md` (founder
approved D1-D4, 2026-12-24). Committed before it was run on any recording.

    python scripts/m13_activity_compare.py extract OUT_DIR TAKE ...
    python scripts/m13_activity_compare.py rule OUT_DIR [LOG.frames.jsonl ...]

`extract` replays takes (names under data/captures, without .wav) on the
engine's schedule and saves numbers per tick, no audio. It is the slow part
(wav2vec2), and takes are independent, so it can run in several processes.
`rule` reads those numbers, prints every condition and the outcome.

Fixed here, where the plan left it open, before any result:

- **Candidates** use the DSP layer's own frames (64 ms every 32 ms). A level
  change compares frames 64 ms apart, which share no audio.
- **Quiet stretches** are changes lying wholly in non-speech, one 32 ms chunk
  away from any speech. Joining quiet pieces would add jumps of its own, so
  nothing is joined. One value per no-music take; the median over takes counts.
- **Medians** (conditions 1 and 2) are over raw windows, before smoothing.
- **Energy** uses the engine's EMAs (6 s, arousal 10 s) and holds arousal
  between eligible windows. Ticks count from 30 s, three arousal time constants.
- **Volume steps** use the clean stream, 0.75 certification, and the 60 s after
  the noted step, as `m12_session_replay.py` does. Arousal is the model's own:
  the M6 correction is not replayed, and is the same for every candidate. The
  three-term energy is reported too; there Shipped must give that script's
  recorded shares (S-VS-Ib 0.000, G-VS-I 0.700), as a check on this one.

Config mirrored: `Config()` defaults, equal to JPad's `.env` for all of this.
Offline; reads `data/` (gitignored), starts no capture.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from sensing import dsp  # noqa: E402
from sensing.config import Config  # noqa: E402
from sensing.state import Ema, TrendTracker  # noqa: E402

SR = 16_000
CHUNK = 512  # Silero chunk, and the DSP hop
LAG = 2  # DSP hops between compared frames: 64 ms, no shared audio
OCTAVES_HZ = (125, 250, 500, 1000, 2000, 4000, 8000)
JUMP_DB = 3.0  # a doubling of power; fixed by the plan, not tuned
BLOCK = 10  # ticks: 20 s
FROM_S = 30.0
STEP_SPAN_S = 60.0
STEP_HARM = 0.20  # M12-05 Rule 2a's size
CANDIDATES = ("shipped", "drop", "movement", "fixed")
REPLACEMENTS = ("movement", "fixed")
DAYS = {  # day: (calm takes, lively takes)
    "10-09": (("ladder-20261009-C1", "ladder-20261009-C4"), ("ladder-20261009-C3",)),
    "11-20": (("m12s-20261120-S-C1", "m12s-20261120-S-C2"), ("m12s-20261120-G-C1", "m12s-20261120-G-C2")),
}
SCALE_TAKE = "ladder-20261009-C3"
STEPS = {"m12s-20261120-S-VS-Ib": 181.0, "m12s-20261120-G-VS-I": 181.0, "m12s-20261026-S-VS-I": 180.0}


# -- pure helpers (tested in tests/test_m13_activity_compare.py) ----------------


def band_levels_db(x: np.ndarray) -> np.ndarray:
    """(frames, 6): level of each octave band per DSP frame."""
    power = np.square(dsp._stft_mags(np.ascontiguousarray(x, dtype=np.float32)))
    f = np.fft.rfftfreq(dsp._FRAME, 1 / SR)
    bands = [power[:, (f >= lo) & (f < hi)].sum(axis=1) for lo, hi in zip(OCTAVES_HZ, OCTAVES_HZ[1:])]
    return 10 * np.log10(np.stack(bands, axis=1) + 1e-12)


def changes(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Per pair of frames 64 ms apart: (mean |dB change| over bands, is this a
    local peak of a >= 3 dB rise in the band-averaged level)."""
    d = band_levels_db(x)
    d = d[LAG:] - d[:-LAG]
    rise = d.mean(axis=1)
    peak = np.zeros(rise.size, dtype=bool)
    peak[1:-1] = (rise[1:-1] >= JUMP_DB) & (rise[1:-1] > rise[:-2]) & (rise[1:-1] >= rise[2:])
    return np.abs(d).mean(axis=1), peak


def raw_terms(x: np.ndarray) -> tuple[float, float, float]:
    """(shipped onsets/s, movement dB, fixed onsets/s) of one window."""
    move, peak = changes(x)
    return dsp.analyze(x.astype(np.float32), SR).onset_density, float(move.mean()), float(peak.sum() / (x.size / SR))


def energy(loudness_dbfs, activity01, speech, arousal) -> float:
    """`frozen_scores.energy_score_until_m13` (the shipped score when this was
    run) with the activity term given on 0..1, or None to drop it, which is
    today's `sensing.state.energy_score`: the other weights renormalise, as they do for arousal."""
    c = lambda v: min(1.0, max(0.0, v))  # noqa: E731
    parts = [(0.30, c((loudness_dbfs + 60) / 50)), (0.25, c(speech))]
    if activity01 is not None:
        parts.append((0.20, c(activity01)))
    if arousal is not None:
        parts.append((0.25, c((arousal + 1) / 2)))
    return sum(w * v for w, v in parts) / sum(w for w, _ in parts)


def separation(calm: np.ndarray, lively: np.ndarray) -> float:
    """Chance that a random lively value beats a random calm one; ties half."""
    s = np.sort(calm)
    below = np.searchsorted(s, lively, "left") + np.searchsorted(s, lively, "right")
    return float(below.mean() / (2 * s.size))


def difference_interval(calm: list[dict], lively: list[dict], a: str, b: str, reps=2000, seed=0):
    """(difference, low, high): separation with `a` minus with `b`, 95 %
    interval from resampling 20 s blocks within each take. Both candidates use
    the same resampled ticks."""
    rng = np.random.default_rng(seed)

    def draw(take):
        n = take[a].size
        starts = rng.integers(0, max(1, n - BLOCK + 1), size=int(np.ceil(n / BLOCK)))
        return (starts[:, None] + np.arange(min(BLOCK, n))).ravel()[:n]

    def diff(pick):
        ci, li = [pick(t) for t in calm], [pick(t) for t in lively]
        val = lambda k: separation(np.concatenate([t[k][i] for t, i in zip(calm, ci)]),  # noqa: E731
                                   np.concatenate([t[k][i] for t, i in zip(lively, li)]))
        return val(a) - val(b)

    boot = [diff(draw) for _ in range(reps)]
    return (diff(lambda t: np.arange(t[a].size)), *np.percentile(boot, [2.5, 97.5]))


def decide(conditions: dict, drop_vs_shipped: dict, drop_harm_ok: bool) -> str:
    """The plan's outcome. `conditions[c]` = {1: bool, 2: bool, 3: {day:
    (diff, low, high)}, 4: bool}; `drop_vs_shipped` = {day: (diff, low, high)}."""
    passed = [c for c in REPLACEMENTS
              if conditions[c][1] and conditions[c][2] and conditions[c][4]
              and all(low > 0 for _, low, _ in conditions[c][3].values())]
    if passed:
        return max(passed, key=lambda c: min(d for d, _, _ in conditions[c][3].values()))
    worse = any(high < 0 for _, _, high in drop_vs_shipped.values())
    return "drop" if drop_harm_ok and not worse else "shipped"


# -- extract ----------------------------------------------------------------------


def extract(take: str, infer) -> dict:
    from analyze_reference import read_wav
    from sensing import aec
    from sensing.vad import VadGate

    config = Config()
    win, hop = int(config.window_s * SR), int(config.hop_s * SR)
    x, thr, lock = read_wav(ROOT / "data" / "captures" / f"{take}.wav"), config.vad_threshold, 0.0
    out = {}
    music = "-MO-" in take or "-VS-" in take
    if music:
        out["raw_terms"] = np.array([raw_terms(x[s:s + win]) for s in range(0, x.size - win + 1, hop)])
        res = aec.cancel(x, read_wav(ROOT / "data" / "captures" / f"{take}.ref.wav"))
        x, thr, lock = res.clean, config.vad_playback_threshold, res.relocks[0] if res.relocks else np.nan
    vad = VadGate(SR, config.window_s, config.vad_threshold)
    vad.load()
    rows, fed, quiet = [], 0, []
    for start in range(0, x.size - win + 1, hop):
        end = start + win
        vad.feed(x[fed:end])
        fed = end
        ratio = vad.speech_ratio(thr)
        arousal = infer(x[start:end])[1] if infer and ratio >= config.emotion_min_speech_ratio else np.nan
        rows.append((end / SR, dsp.analyze(x[start:end], SR).rms_dbfs, ratio, arousal, *raw_terms(x[start:end])))
    if not music:
        from collections import deque

        whole = VadGate(SR, config.window_s, config.vad_threshold)
        whole.load()
        whole._probs = deque(maxlen=10**7)  # the whole take, not one window
        whole.feed(x)
        talk = np.array(whole._probs) >= thr
        move, peak = changes(x[: talk.size * CHUNK])
        # Pair i spans chunks i .. i+3 (two 1024-sample frames, 1024 apart).
        near = np.convolve(talk, np.ones(6), "full")  # talk in chunks i-1 .. i+4
        ok = near[4:4 + move.size] == 0
        quiet = [ok.sum() * CHUNK / SR, move[ok].mean(), peak[ok].sum() / (ok.sum() * CHUNK / SR)] if ok.any() else []
    return {**out, "rows": np.array(rows), "lock": lock, "quiet": np.array(quiet)}


# -- rule -------------------------------------------------------------------------


def smoothed(rows: np.ndarray, scale: dict, three_term=False) -> dict:
    """Per tick: t, and energy under each candidate, with the engine's EMAs."""
    config = Config()
    tau = config.smooth_tau_dsp_s
    loud, sp, ar = Ema(tau), Ema(tau), Ema(config.smooth_tau_emotion_s)
    act = {k: Ema(tau) for k in ("shipped", *REPLACEMENTS)}
    out, held = {k: [] for k in ("t", *CANDIDATES)}, None
    for t, level, ratio, arousal, *terms in rows:
        held = held if np.isnan(arousal) else arousal
        a = ar.update(held, t) if held is not None and not three_term else None
        lv, s = loud.update(level, t), sp.update(ratio, t)
        out["t"].append(t)
        out["drop"].append(energy(lv, None, s, a))
        for k, raw in zip(act, terms):
            v = act[k].update(raw, t)
            lo, hi = scale[k]
            out[k].append(energy(lv, (v - lo) / (hi - lo), s, a))
    return {k: np.array(v) for k, v in out.items()}


def trend_of(t, e) -> np.ndarray:
    config = Config()
    tracker = TrendTracker(config.trend_horizon_s, config.trend_slope_threshold)
    return np.array([tracker.update(float(v), float(x)) for x, v in zip(t, e)])


def picks(frames) -> list:
    """The shipped Mapper's emissions on logged frames: (time, cell, action)."""
    import dataclasses

    from mapping.config import MappingConfig
    from mapping.mapper import Mapper
    from sensing.state import HeadcountBucket, RoomState

    names = {f.name for f in dataclasses.fields(RoomState)}
    mapper, out = Mapper(MappingConfig()), []
    for f in frames:
        d = {k: v for k, v in f.items() if k in names}
        d["headcount_bucket"] = HeadcountBucket(d["headcount_bucket"]) if d["headcount_bucket"] else None
        r = mapper.update(RoomState(**d))
        if r is not None:
            out.append((r.timestamp, r.matched_cell, r.energy_action))
    return out


def report_logs(paths) -> None:
    """Reported, not ruled on. The `picks` line was added after the rule was read."""
    from layer_review_survey import unique_frames
    from mapping.mapper import GUARD_CELL

    for path in paths:
        f = unique_frames(path)
        without = [dict(x) for x in f]
        for pre in ("", "clean_"):
            g = [x for x in f if x.get(pre + "energy") is not None]
            if not g:
                continue
            t = [x["timestamp"] for x in g]
            e = {k: np.array([energy(x[pre + "loudness_dbfs"], x[pre + "activity_density"] / 4 if k == "shipped" else None,
                                     x["speech_ratio"], x["arousal"]) for x in g]) for k in ("shipped", "drop")}
            off = np.abs(e["shipped"] - [x[pre + "energy"] for x in g])
            tr = {k: trend_of(t, v) for k, v in e.items()}
            same = np.mean(tr["shipped"] == np.array([x[pre + "trend"] for x in g]))
            print(f"{Path(path).name} {pre}energy: {len(g)} frames; control: Shipped vs logged energy off by at most "
                  f"{off.max():.3f}, trend agrees {same:.3f}; Drop - Shipped median {np.median(e['drop'] - e['shipped']):+.3f}, "
                  f"trend differs {np.mean(tr['drop'] != tr['shipped']):.3f}")
            for x, v, w in zip((w for w, y in zip(without, f) if y.get(pre + "energy") is not None), e["drop"], tr["drop"]):
                x.update({pre + "energy": float(v), pre + "trend": str(w)})
            for k, v in tr.items():
                print("   ", k, {n: round(float(np.mean(v == n)), 3) for n in ("rising", "stable", "falling")})
        old, new = picks(f), picks(without)
        ruled = [sum(c[0] != GUARD_CELL for _, c, _ in p) for p in (old, new)]
        print(f"    picks: rulebook {ruled[0]} -> {ruled[1]}, identical {len(set(old) & set(new))} of {len(old)}")


def cmd_rule(a) -> None:
    takes = {p.stem: dict(np.load(p)) for p in sorted(Path(a.out).glob("*.npz"))}
    col = {"shipped": 4, "movement": 5, "fixed": 6}
    med = lambda take, k: float(np.median(takes[take]["rows"][:, col[k]]))  # noqa: E731
    noise = np.random.default_rng(0).standard_normal(200 * SR)
    noise_med = {}
    for amp in (1e-3, 0.1):
        v = np.array([raw_terms(amp * noise[s:s + 5 * SR]) for s in range(0, noise.size - 5 * SR + 1, 2 * SR)])
        noise_med[amp] = dict(zip(col, np.median(v, axis=0)))
    quiet = {k: v["quiet"] for k, v in takes.items() if v["quiet"].size}
    q_med = {k: float(np.median([q[i] for q in quiet.values()])) for i, k in ((1, "movement"), (2, "fixed"))}
    scale = {"shipped": (0.0, 4.0), **{k: (noise_med[0.1][k], med(SCALE_TAKE, k)) for k in REPLACEMENTS}}
    talk = [t for calm, lively in DAYS.values() for t in (*calm, *lively)]

    print("medians, raw windows:       shipped  movement  fixed")
    for name, m in [(f"white noise x{amp}", m) for amp, m in noise_med.items()] + [(t, {k: med(t, k) for k in col}) for t in talk]:
        print(f"  {name:24s} {m['shipped']:7.2f} {m['movement']:8.2f} {m['fixed']:7.2f}")
    print(f"  quiet stretches ({len(quiet)} takes, {sum(q[0] for q in quiet.values()):.0f} s): median "
          f"{q_med['movement']:.2f} / {q_med['fixed']:.2f}, highest take {max(q[1] for q in quiet.values()):.2f} / {max(q[2] for q in quiet.values()):.2f}")
    print("  scale", {k: (round(float(lo), 2), round(float(hi), 2)) for k, (lo, hi) in scale.items()})

    sm = {t: smoothed(takes[t]["rows"], scale) for t in takes if t in talk}
    late = {t: {k: v[s["t"] >= FROM_S] for k, v in s.items()} for t, s in sm.items()}
    day = {d: ([late[t] for t in calm], [late[t] for t in lively]) for d, (calm, lively) in DAYS.items()}
    print("separation of lively from calm:")
    for d, (calm, lively) in day.items():
        print(f"  {d}", {k: round(separation(np.concatenate([t[k] for t in calm]), np.concatenate([t[k] for t in lively])), 3)
                         for k in CANDIDATES})

    harm = {}
    for t, at in STEPS.items():
        for three in (False, True):
            s = smoothed(takes[t]["rows"], scale, three)
            after = (s["t"] >= at) & (s["t"] < at + STEP_SPAN_S)
            r = {k: float(np.mean(trend_of(s["t"], s[k])[after] == "rising")) for k in CANDIDATES}
            print(f"step {t}{' three-term' if three else ''}: clean_trend rising after", {k: round(v, 3) for k, v in r.items()})
            if not three:
                harm[t] = r
    ok4 = {k: all(r[k] - r["shipped"] < STEP_HARM for r in harm.values()) for k in CANDIDATES}

    cond = {}
    for k in REPLACEMENTS:
        cond[k] = {
            1: max(q_med[k], *(m[k] for m in noise_med.values())) < min(med(t, k) for t in talk),
            2: all(min(med(t, k) for t in lively) > max(med(t, k) for t in calm) for calm, lively in DAYS.values()),
            3: {d: difference_interval(*v, k, "drop") for d, v in day.items()},
            4: ok4[k],
        }
        print(k, {n: v if n != 3 else {d: tuple(round(float(x), 3) for x in i) for d, i in v.items()} for n, v in cond[k].items()})
    dvs = {d: difference_interval(*v, "drop", "shipped") for d, v in day.items()}
    print("drop - shipped", {d: tuple(round(float(x), 3) for x in i) for d, i in dvs.items()}, "condition 4:", ok4["drop"])
    print("OUTCOME:", decide(cond, dvs, ok4["drop"]))

    print("music alone (medians from first lock), raw / after the canceller:")
    for t in (t for t in takes if "-MO-" in t):
        r, raw, lock = takes[t]["rows"], takes[t]["raw_terms"], float(takes[t]["lock"])
        keep = r[:, 0] - 5 >= lock if lock == lock else np.ones(len(r), bool)
        print(f"  {t}{'' if lock == lock else ' (never locked)'}", " ".join(
            f"{k} {np.median(raw[keep, i]):.2f}/{np.median(r[keep, 4 + i]):.2f}" for i, k in enumerate(col)))
    report_logs(a.logs)


def cmd_extract(a) -> None:
    from sensing.emotion import load_model

    needs = {t for calm, lively in DAYS.values() for t in (*calm, *lively)} | set(STEPS)
    infer = load_model(Config().emotion_model, 2)[2] if needs & set(a.takes) else None
    Path(a.out).mkdir(parents=True, exist_ok=True)
    for t in a.takes:
        np.savez(Path(a.out) / f"{t}.npz", **extract(t, infer if t in needs else None))
        print("done", t, flush=True)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(required=True)
    q = sub.add_parser("extract")
    q.add_argument("out")
    q.add_argument("takes", nargs="+")
    q.set_defaults(fn=cmd_extract)
    q = sub.add_parser("rule")
    q.add_argument("out")
    q.add_argument("logs", nargs="*")
    q.set_defaults(fn=cmd_rule)
    a = p.parse_args()
    a.fn(a)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
