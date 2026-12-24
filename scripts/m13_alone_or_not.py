"""M13-02: does the upper quartile of voice-segment distances tell one person
from more than one? Protocol and rules: `docs/M13-02-PLAN.md` (founder approved
D1-D5, 2026-12-24). Stage 1 (existing recordings) was committed before it was
run on any of them, and fixed `CUT`. Stage 2 (new voices, `docs/
LIVE-SESSION-M13-02-STAGE2.md`) was committed before any of them was recorded.

    python scripts/m13_alone_or_not.py measure TAKE ... >> OUT.jsonl
    python scripts/m13_alone_or_not.py rule OUT.jsonl
    python scripts/m13_alone_or_not.py takes          (what stage 1 covers)
    python scripts/m13_alone_or_not.py rule2 OUT.jsonl [--leave-out ID=REASON ...]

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

Stage 2 takes are `m13s-DATE-WHO-HOW`: WHO is V1 (a guest alone), F+V1 or V1+V2
(a pair, F the founder); HOW is nat, ani or H (natural talk over track H). A
trailing b is a re-take and replaces the original. Fixed before recording:

- A value on the cut reads "not alone".
- Today's headcount is the shipped estimator and smoother replayed from cold on
  the same audio (`m12_session_replay.replay_mode`), and shows the bucket with
  the most updates. A tie counts as misread.
- A verdict needs four guests who each have a usable nat, ani and H take, and a
  usable pair take with and without music, and at least one pair of two guests
  with and without music (founder, 2026-12-24: one-guest visits are allowed, but
  not only those). Less is INCOMPLETE, not a fail.
- `--leave-out` is for what the founder noted on the night (someone else talked,
  a wrong track), given before the scores are read.

Config mirrored: `Config()` defaults, equal to JPad's `.env` for all of this;
canceller without M12-10 step 2, for both stages: the cut was set on it, so
`measure` refuses another one. Offline; starts no capture.
"""

from __future__ import annotations

import argparse
import json
import re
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
CUT = 0.8913  # stage 1, FIELD-NOTES 2026-12-24; never moved after it
STAGE2_ID = re.compile(r"^m13s-(?P<date>\d{8})-(?P<who>V\d+|(?:F|V\d+)\+V\d+)-(?P<how>nat|ani|H)(?P<re>b?)$")
MIN_GUESTS = 4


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


def stage2(takes: list[dict]) -> dict:
    """The plan's rule. Each take: `who` (list of voices), `how`, `upper`, and
    `shipped` (updates per bucket of today's headcount). Usable takes only."""
    def ours_wrong(t):
        return (t["upper"] >= CUT) != (len(t["who"]) > 1)

    def shipped_wrong(t):
        solo = t["shipped"].get("solo", 0)
        other = max((n for b, n in t["shipped"].items() if b != "solo"), default=0)
        return other >= solo if len(t["who"]) == 1 else solo >= other

    guests = {v for t in takes for v in t["who"] if v != "F"}
    has = lambda v, how, n: any(v in t["who"] and t["how"] in how and len(t["who"]) == n for t in takes)  # noqa: E731
    complete = {v for v in guests if all(has(v, (h,), 1) for h in ("nat", "ani", "H"))
                and has(v, ("nat",), 2) and has(v, ("H",), 2)}
    new_pair = all(any(len(t["who"]) == 2 and "F" not in t["who"] and t["how"] == h for t in takes) for h in ("nat", "H"))
    held = {}
    for name, music in (("1 without music", False), ("2 with music", True)):
        part = [t for t in takes if (t["how"] == "H") == music]
        solo = [t["id"] for t in part if len(t["who"]) == 1 and ours_wrong(t)]
        pair = [t["id"] for t in part if len(t["who"]) == 2 and ours_wrong(t)]
        held[name] = {"holds": not solo and len(pair) <= 1, "solo misread": solo, "pairs missed": pair}
    ours, shipped = sum(map(ours_wrong, takes)), sum(map(shipped_wrong, takes))
    held["3 better than today"] = {"holds": ours < shipped, "misread here": ours, "misread by today's headcount": shipped}
    one, two, three = (c["holds"] for c in held.values())
    if len(complete) < MIN_GUESTS:
        outcome = f"INCOMPLETE: {len(complete)} of {MIN_GUESTS} guests"
    elif not new_pair:
        outcome = "INCOMPLETE: no pair of two guests, with and without music"
    elif one and two and three:
        outcome = "PASS: a change plan"
    elif one and three:
        outcome = "FILED: works only without music, no change plan"
    else:
        outcome = "DROPPED"
    return {"guests": len(complete), "conditions": held, "outcome": outcome}


def measure(take: str, embed) -> dict:
    from collections import deque

    from analyze_reference import read_wav
    from sensing import aec
    from sensing.headcount import speech_segments
    from sensing.vad import VadGate

    if hasattr(aec, "LONG_POWER_FLOOR"):
        raise SystemExit("this canceller has M12-10 step 2; the cut was set without it (docs/M13-02-PLAN.md)")
    new = STAGE2_ID.match(take)
    x, thr, lock = read_wav(CAPTURES / f"{take}.wav"), 0.5, 0.0
    x = mic = x[: int(END_S.get(take, 1e9) * SR)]
    if "-MX-" in take or (new and new["how"] == "H"):
        res = aec.cancel(x, read_wav(CAPTURES / f"{take}.ref.wav"))
        x, thr, lock = res.clean, 0.75, res.relocks[0] if res.relocks else None
    elif take in REPORTED and "m7-gate" not in take:
        thr = 0.75  # music was playing
    out = {"take": take, "locked": lock is not None, "buffers": 0}
    if new:
        out["shipped"] = shipped_buckets(mic, x, thr == 0.75, lock, embed)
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


def shipped_buckets(mic, stream, playback, lock, embed) -> dict:
    """Updates per bucket of the shipped headcount, from the first lock on."""
    from m12_session_replay import Take, replay_mode, summarize
    from sensing.config import Config

    config = Config()
    rows = replay_mode(mic, stream, stream, playback, config, embed, "on")
    return summarize(rows, Take("x", "S", "MX" if playback else "C"), lock if playback else None, config).get("buckets", {})


def cmd_rule2(a) -> None:
    got = {r["take"]: r for r in map(json.loads, Path(a.path).read_text(encoding="utf-8").splitlines())}
    left = dict(s.split("=", 1) for s in a.leave_out)
    unknown = [t for t in (*got, *left) if not STAGE2_ID.match(t)] + [t for t in left if t not in got]
    if unknown:
        raise SystemExit(f"not stage 2 takes, or not measured: {unknown}")
    use = []
    for t, r in sorted(got.items()):
        m = STAGE2_ID.match(t)
        why = left.get(t) or ("replaced by its re-take" if t + "b" in got and t + "b" not in left else None) or (
            None if r["locked"] else "never locked") or (None if r["buffers"] else "too little speech")
        value = f"upper {r['upper']:.3f} {'not alone' if r['upper'] >= CUT else 'alone'}" if r["buffers"] else ""
        print(f"  {t:28s} {r['buffers']:3d} buffers  {value:24s} today's headcount {r['shipped']}{'  LEFT OUT: ' + why if why else ''}")
        if not why:
            use.append({"id": t, "who": m["who"].split("+"), "how": m["how"], "upper": r["upper"], "shipped": r["shipped"]})
    print(json.dumps(stage2(use), indent=2))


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
    q = sub.add_parser("rule2")
    q.add_argument("path")
    q.add_argument("--leave-out", action="append", default=[], metavar="ID=REASON")
    q.set_defaults(fn=cmd_rule2)
    q = sub.add_parser("takes")
    q.set_defaults(fn=lambda a: print(*ALONE, *NOT_ALONE, *REPORTED, sep="\n"))
    a = p.parse_args()
    a.fn(a)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
