"""M13-02 stage 1: does the upper quartile of voice-segment distances tell one
person from four on the recordings that already exist? Protocol and rule:
`docs/M13-02-PLAN.md` (founder approved D1-D5, 2026-12-24). Committed before it
was run on any recording.

    python scripts/m13_alone_or_not.py measure TAKE ... >> OUT.jsonl
    python scripts/m13_alone_or_not.py rule OUT.jsonl
    python scripts/m13_alone_or_not.py takes          (what stage 1 covers)

`measure` prints one JSON line per take, numbers only. Takes are independent,
so it can run in several processes. A buffer is the last 90 s of certified
speech, cut into segments that share no audio, read every 10 s from 60 s after
the first segment, and only with 10 segments or more. These are the settings of
`layer_review_survey.py distance`, whose recorded medians this must reproduce.
A take's value is the median of its buffers.

Fixed here, where the plan left it open, before any result:

- 10-26 S-C1 stops at 178 s, before a notification chime, and it and S-C1b-far
  count, although M12-05 left them out. That was for the reader's position,
  which matters to energy; here a second position is a harder test.
- The re-takes stand in for the gated G-MX-I32 and G-MX-I76.
- The 12-10 clip is read on the stream the live canceller produced.

Config mirrored: `Config()` defaults, equal to JPad's `.env` for all of this;
canceller as on `main`, without M12-10 step 2. Offline; starts no capture.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

SR = 16_000
CHUNK = 512
BUFFER_S = 90.0
CAPTURES = ROOT / "data" / "captures"
_TRACKS = [f"{t}{v}" for t in "HIJ" for v in (32, 66, 76)]
ALONE = [
    *(f"capture-20260906-{t}" for t in (180847, 181820, 182419, 182805, 194403)), "live-20260906-184457",
    *(f"ladder-20261009-C{i}" for i in (1, 2, 3, 4)),
    *(f"m12s-20261026-S-{c}" for c in ("C1", "C1b-far", "C1b", "C2")), "m12s-20261120-S-C1", "m12s-20261120-S-C2",
    *(f"m12s-{d}-S-MX-{t}" for d in (20261026, 20261120) for t in _TRACKS),
]
NOT_ALONE = [
    "m12s-20261120-G-C1", "m12s-20261120-G-C2",
    *(f"m12s-20261120-G-MX-{t}{'b' if t in ('I32', 'I76') else ''}" for t in _TRACKS),
]
REPORTED = ["live-clip-20261210-224624.clean", "m7-gate-2026-07-15", "m7-partf-2026-09-30-16k"]
END_S = {"m12s-20261026-S-C1": 178.0}


def pair_quantiles(emb: np.ndarray) -> tuple[float, float]:
    """(median, upper quartile) of the pairwise cosine distances."""
    d = 1.0 - emb @ emb.T
    return tuple(float(q) for q in np.percentile(d[np.triu_indices(len(emb), 1)], [50, 75]))


def stage1(alone: dict, not_alone: dict) -> dict:
    """The plan's stop rule on take values. Overlap, a tie included, stops it;
    otherwise the cut is halfway between the two nearest takes."""
    hi, lo = max(alone, key=alone.get), min(not_alone, key=not_alone.get)
    go = alone[hi] < not_alone[lo]
    return {"go": go, "highest_alone": (hi, alone[hi]), "lowest_not_alone": (lo, not_alone[lo]),
            "cut": (alone[hi] + not_alone[lo]) / 2 if go else None}


def measure(take: str, embed) -> dict:
    from collections import deque

    from analyze_reference import read_wav
    from sensing import aec
    from sensing.headcount import speech_segments
    from sensing.vad import VadGate

    x, thr, lock = read_wav(CAPTURES / f"{take}.wav"), 0.5, 0.0
    x = x[: int(END_S.get(take, 1e9) * SR)]
    if "-MX-" in take:
        res = aec.cancel(x, read_wav(CAPTURES / f"{take}.ref.wav"))
        x, thr, lock = res.clean, 0.75, res.relocks[0] if res.relocks else None
    elif take in REPORTED and "m7-gate" not in take:
        thr = 0.75  # music was playing
    out = {"take": take, "locked": lock is not None, "buffers": 0}
    vad = VadGate(SR, 5.0, thr)
    vad.load()
    vad._probs = deque(maxlen=10**7)  # the whole take, not one window
    vad.feed(x)
    mask = np.array(vad._probs) >= thr
    x = x[: mask.size * CHUNK]
    mask[: int((lock or 0.0) * SR) // CHUNK] = False
    cut = dict(overlap=0.0, max_segments=10**6)
    segs = speech_segments(x, mask, SR, **cut)
    at = np.array([p[0] / SR for p in speech_segments(np.arange(x.size), mask, SR, **cut)])
    if not segs:
        return out
    emb = np.vstack([embed(segs[i:i + 8]) for i in range(0, len(segs), 8)])
    rows = []
    for t in np.arange(at.min() + 60, at.max() + 1, 10):
        i = np.flatnonzero((at <= t) & (at > t - BUFFER_S))
        if i.size >= 10:
            rows.append((t, *pair_quantiles(emb[i])))
    if rows:
        q = np.array(rows)
        out.update(buffers=len(q), median=round(float(np.median(q[:, 1])), 4), upper=round(float(np.median(q[:, 2])), 4),
                   upper_range=[round(float(v), 4) for v in (q[:, 2].min(), q[:, 2].max())],
                   series=[[round(float(v), 3) for v in r] for r in rows])
    return out


def cmd_measure(a) -> None:
    from sensing.headcount import load_ecapa

    embed = load_ecapa("speechbrain/spkrec-ecapa-voxceleb", 2)
    for take in a.takes:
        print(json.dumps(measure(take, embed)), flush=True)


def cmd_rule(a) -> None:
    got = {r["take"]: r for r in map(json.loads, Path(a.path).read_text(encoding="utf-8").splitlines())}
    missing = [t for t in (*ALONE, *NOT_ALONE) if t not in got]
    if missing:
        raise SystemExit(f"not measured: {missing}")
    usable = lambda t: got[t]["locked"] and got[t]["buffers"]  # noqa: E731
    for name, takes in (("ALONE", ALONE), ("NOT ALONE", NOT_ALONE), ("reported only", REPORTED)):
        print(name)
        for t in takes:
            r = got.get(t)
            if r is None:
                continue
            note = "" if usable(t) else "  LEFT OUT: " + ("too little speech" if r["locked"] else "never locked")
            values = f"upper {r['upper']:.3f} ({r['upper_range'][0]:.3f}-{r['upper_range'][1]:.3f})  median {r['median']:.3f}" if r["buffers"] else ""
            print(f"  {t:34s} {r['buffers']:3d} buffers  {values}{note}")
    for key in ("upper", "median"):
        res = stage1(*({t: got[t][key] for t in takes if usable(t)} for takes in (ALONE, NOT_ALONE)))
        print(f"{'RULE' if key == 'upper' else 'for comparison'}, {key}:", res)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(required=True)
    q = sub.add_parser("measure")
    q.add_argument("takes", nargs="+")
    q.set_defaults(fn=cmd_measure)
    q = sub.add_parser("rule")
    q.add_argument("path")
    q.set_defaults(fn=cmd_rule)
    q = sub.add_parser("takes")
    q.set_defaults(fn=lambda a: print(*ALONE, *NOT_ALONE, *REPORTED, sep="\n"))
    a = p.parse_args()
    a.fn(a)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
