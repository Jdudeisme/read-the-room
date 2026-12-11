"""M12-10 step 1: why the canceller's output gets louder than its input at
some song changes (docs/M12-10-PLAN.md, approved 2026-12-11).

Offline diagnosis only. `aec.py` is not edited: the script drives the same
`StreamingCanceller` the live path runs, with its `MdfFilter` swapped for
`InstrumentedFilter`, which records the filter's state at every block. In
`current` mode its `process` is a verbatim copy of `MdfFilter.process`, and a
test pins it bit-identical to `aec.cancel`. Two counterfactual modes test the
hypothesis; they are diagnostics, NOT the step 2 fix candidates, and their
constants are unmeasured:
- `sumnorm`: the step normalised by the reference power summed over all
  partitions (the standard MDF form), not by the newest block's smoothed
  power times P;
- `freeze`: adaptation paused (rate 0) inside given windows, e.g. through a
  song change. If the excess energy vanishes, adaptation during the change
  inflates the filter; if it stays, the filter learned on the old music is
  itself wrong for the new.

The hypothesis (plan): `_pxx` tracks only the newest 16 ms block (tau ~150
ms), but the gradient uses all 13 partitions (208 ms). At a loud -> quiet
change the normaliser falls while the older partitions are still loud, so
each step is too big. `overstep` measures that: per bin, the summed
partition power over the normaliser, P * _pxx + reg; ~1 in steady music.

    python scripts/m12_10_transients.py clip data/captures/live-clip-20261210-224624 \\
        --event skips=22:47:34 --event pick=22:48:38 ...
    python scripts/m12_10_transients.py synthetic data/captures/m12s-20261120-S-MO-H32 \\
        --talk data/captures/m12s-20261120-G-C1

`clip` places events by the sidecar's `started_at` (local wall clock).
`synthetic` builds mic = room(reference) + talk from real recordings: the
room is the impulse response the canceller learns on the music-only take,
the talk is a talk-only take recorded in the same room, and the cases are
the plan's (a) loud -> quiet -> loud, (a2) the same with the quiet part
high-passed (different material), (b) a 2 s silent gap, and (c) reference
slips of 15, 30 and 200 ms, plus `nearsilent` (3 s at -60 dBFS between loud
passages), added after the clip showed the blow-up there. Each runs with and without talk.

Per event it prints, for each mode: seconds after the event (to +25 s, in
0.5 s bins) where the output is louder than the input, the peak excess, the
filter norm's peak relative to just before the event, the peak `overstep`,
rollbacks, and the guard's longest streak. `--trace` adds the 0.5 s bins.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sensing import aec  # noqa: E402
from sensing.aec import (  # noqa: E402
    BLOCK, DIVERGE_BLOCKS, DIVERGE_RATIO, ERLE_SMOOTH, KEEP_FILTER_MIN_ERLE_DB,
    POWER_SMOOTH, REG_FRACTION, SNAPSHOT_BLOCKS, SR,
)

MODES = ("current", "sumnorm", "freeze")
BIN_S = 0.5  # summary resolution
PRE_S, POST_S = 2.0, 25.0  # event window
FREEZE_S = (-0.1, 20.0)  # freeze mode: adaptation off over [t0-0.1, t0+20]


class InstrumentedFilter(aec.MdfFilter):
    """`MdfFilter` that records its state per block. `current` mode is the
    production arithmetic, line for line."""

    def __init__(self, mode: str = "current", freeze: list[tuple[float, float]] | None = None):
        if mode not in MODES:
            raise ValueError(mode)
        self.mode = mode
        self.freeze = freeze or []
        self.t = 0.0  # set by the runner before each block
        self.log: dict[str, list] = {k: [] for k in (
            "t", "e_in", "e_out", "ref_pow", "overstep", "wnorm", "streak", "rate")}
        super().__init__()

    def _frozen(self) -> bool:
        return self.mode == "freeze" and any(a <= self.t < b for a, b in self.freeze)

    def _record(self, d, out, ref_block, overstep, rate):
        lg = self.log
        lg["t"].append(self.t)
        lg["e_in"].append(float(np.mean(np.asarray(d, np.float64) ** 2)))
        lg["e_out"].append(float(np.mean(np.asarray(out, np.float64) ** 2)))
        lg["ref_pow"].append(float(np.mean(np.asarray(ref_block, np.float64) ** 2)))
        lg["overstep"].append(overstep)
        lg["wnorm"].append(float(np.sqrt(np.sum(np.abs(self.W) ** 2))))
        lg["streak"].append(self._diverging)
        lg["rate"].append(rate)

    def process(self, mic_block: np.ndarray, ref_block: np.ndarray) -> np.ndarray:
        # Verbatim MdfFilter.process (aec.py), plus the two marked variants
        # and the recording. Keep in step with aec.py: a test compares them.
        B = self.B
        x2 = np.concatenate((self._prev_ref, ref_block))
        self._prev_ref = ref_block.astype(np.float64, copy=True)
        self.X = np.roll(self.X, 1, axis=0)
        self.X[0] = np.fft.rfft(x2)
        if not np.any(self.X):
            out = mic_block.copy()
            self._record(mic_block, out, ref_block, float("nan"), 0.0)
            return out
        Y = np.sum(self.W * self.X, axis=0)
        y = np.fft.irfft(Y)[B:]
        d = mic_block.astype(np.float64)
        e = d - y
        D = np.fft.rfft(np.concatenate((np.zeros(B), d)))
        Yb = np.fft.rfft(np.concatenate((np.zeros(B), y)))
        a = POWER_SMOOTH
        self._pxx = a * self._pxx + (1 - a) * np.abs(self.X[0]) ** 2
        self._sdd = a * self._sdd + (1 - a) * np.abs(D) ** 2
        self._syy = a * self._syy + (1 - a) * np.abs(Yb) ** 2
        self._sdy = a * self._sdy + (1 - a) * D * np.conj(Yb)
        self._sdx = a * self._sdx + (1 - a) * D * np.conj(self.X[0])
        coh_dy = np.abs(self._sdy) ** 2 / (self._sdd * self._syy + 1e-30)
        coh_dx = np.abs(self._sdx) ** 2 / (self._sdd * self._pxx + 1e-30)
        rate = np.clip(np.maximum(coh_dy, coh_dx), 0.0, 1.0)
        if self._frozen():  # variant: freeze
            rate = np.zeros_like(rate)
        E = np.fft.rfft(np.concatenate((np.zeros(B), e)))
        reg = REG_FRACTION * (np.mean(self._pxx) + 1e-12)
        pall = np.sum(np.abs(self.X) ** 2, axis=0)
        norm = self._pxx * self.P + reg
        overstep = float(np.median(pall / norm))
        if self.mode == "sumnorm":  # variant: partition-summed normalisation
            norm = pall + REG_FRACTION * (np.mean(pall) + 1e-12)
        step = self.mu * rate / norm
        G = np.conj(self.X) * (step * E)
        g = np.fft.irfft(G, axis=1)
        g[:, B:] = 0.0
        self.W += np.fft.rfft(g, axis=1)
        b = ERLE_SMOOTH
        self._pd = b * self._pd + (1 - b) * float(np.mean(d**2))
        self._pe = b * self._pe + (1 - b) * float(np.mean(e**2))
        self._since_snapshot += 1
        if self._since_snapshot >= SNAPSHOT_BLOCKS and self.recent_erle_db > KEEP_FILTER_MIN_ERLE_DB:
            self._good = self.W.copy()
            self._good_peak = self._peak()
            self._since_snapshot = 0
        if np.mean(e**2) > DIVERGE_RATIO * np.mean(d**2) + 1e-20:
            self._diverging += 1
            if self._diverging >= DIVERGE_BLOCKS:
                good = self._good
                self._diverging = 0
                if good is not None:
                    self.W = good.copy()
                    self.rollbacks += 1
                else:
                    self.reset()
                    self.divergence_resets += 1
                out = mic_block.copy()
                self._record(d, out, ref_block, overstep, float(np.median(rate)))
                return out
        else:
            self._diverging = 0
        out = e.astype(mic_block.dtype, copy=False)
        self._record(d, out, ref_block, overstep, float(np.median(rate)))
        return out


def run(mic: np.ndarray, ref: np.ndarray, mode: str = "current",
        freeze: list[tuple[float, float]] | None = None):
    """`aec.cancel`, with the instrumented filter. Returns (clean, filter,
    CancelResult). Blocks before the first lock bypass the filter, so the
    log covers locked blocks only (its own `t` column)."""
    mic = np.asarray(mic, dtype=np.float32)
    clean = mic.copy()
    sc = aec.StreamingCanceller()
    filt = InstrumentedFilter(mode, freeze)
    sc.filt = filt
    get = aec.array_reader(ref)
    for start in range(0, mic.size - BLOCK + 1, BLOCK):
        filt.t = start / SR
        clean[start : start + BLOCK] = sc.process(mic[start : start + BLOCK], get)
    res = sc.result
    res.clean = clean
    return clean, filt, res


def _db(num: float, den: float) -> float:
    return 10 * np.log10((num + 1e-20) / (den + 1e-20))


def event_summary(filt: InstrumentedFilter, res, t0: float) -> dict:
    """One event's numbers from a run: excess energy per BIN_S bin over
    [t0, t0 + POST_S], and the filter's state through it."""
    lg = {k: np.asarray(v) for k, v in filt.log.items()}
    t = lg["t"]
    if t.size == 0:
        return {"locked": False}
    bins = []
    for b0 in np.arange(t0 - PRE_S, t0 + POST_S, BIN_S):
        m = (t >= b0) & (t < b0 + BIN_S)
        if not m.any():
            continue
        bins.append((round(float(b0 - t0), 2), _db(lg["e_out"][m].sum(), lg["e_in"][m].sum()),
                     10 * np.log10(lg["ref_pow"][m].mean() + 1e-20),
                     (float(np.nanmax(lg["overstep"][m])) if np.isfinite(lg["overstep"][m]).any() else float("nan")), float(lg["wnorm"][m].max()),
                     int(lg["streak"][m].max())))
    post = [x for x in bins if x[0] >= 0]
    before = (t >= t0 - 1.0) & (t < t0)
    w0 = float(lg["wnorm"][before].mean()) if before.any() else float("nan")
    inwin = (t >= t0) & (t < t0 + POST_S)
    rb = [x for x in res.relocks if t0 - PRE_S <= x < t0 + POST_S]
    return {
        "locked": True,
        "louder_s": BIN_S * sum(1 for x in post if x[1] > 0),
        "peak_excess_db": max((x[1] for x in post), default=float("nan")),
        "w_ratio": (max((x[4] for x in post), default=float("nan")) / w0) if w0 > 0 else float("nan"),
        "overstep_peak": max((x[3] for x in post), default=float("nan")),
        "streak_max": max((x[5] for x in post), default=0),
        "relocks": len(rb),
        "bins": bins,
        "rate_med": float(np.median(lg["rate"][inwin])) if inwin.any() else float("nan"),
    }


def total_rollbacks(res) -> int:
    return int(res.rollbacks)


def print_event(name: str, rows: dict[str, dict], trace: bool) -> None:
    print(f"\n{name}")
    print("  mode      louder_s  peak dB  |W| peak/before  overstep peak  guard streak  relocks  rate med")
    for mode, s in rows.items():
        if not s.get("locked"):
            print(f"  {mode:9s} (not locked)")
            continue
        print(f"  {mode:9s} {s['louder_s']:8.1f} {s['peak_excess_db']:8.1f} {s['w_ratio']:15.2f}"
              f" {s['overstep_peak']:14.1f} {s['streak_max']:13d} {s['relocks']:8d} {s['rate_med']:9.2f}")
    if trace:
        for mode, s in rows.items():
            if not s.get("locked"):
                continue
            print(f"  trace [{mode}]: t-t0  excess dB  ref dB  overstep  |W|  streak")
            for b in s["bins"]:
                print(f"    {b[0]:6.1f} {b[1]:9.1f} {b[2]:7.1f} {b[3]:9.1f} {b[4]:7.3f} {b[5]:4d}")


# -- inputs -------------------------------------------------------------------


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path)) as w:
        if w.getframerate() != SR or w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise SystemExit(f"{path}: expected 16 kHz mono 16-bit")
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0


def clip_event_times(sidecar: dict, events: list[str]) -> list[tuple[str, float]]:
    """NAME=HH:MM:SS (local wall clock, the clip's date) -> seconds into the clip."""
    start = float(sidecar["started_at"])
    day = dt.datetime.fromtimestamp(start).date()
    out = []
    for e in events:
        name, hms = e.split("=", 1)
        wall = dt.datetime.combine(day, dt.time.fromisoformat(hms)).timestamp()
        out.append((name, wall - start))
    return out


def build_synthetic(music: np.ndarray, h: np.ndarray, talk: np.ndarray | None,
                    case: str, rng: np.random.Generator):
    """(mic, ref, t0) for one plan case. 60 s of loud music to converge, the
    event at t0 = 60 s, then 30 s more. The mic is the room's response to
    what actually played plus talk (or a -70 dBFS floor); `ref` is what the
    loopback delivered, which differs from what played only in the slip
    cases."""
    t0 = 60.0
    n0, nq, nt = int(t0 * SR), int(15 * SR), int(30 * SR)
    loud = music[: n0 + nq + nt].astype(np.float64)
    played = loud.copy()
    if case in ("step", "step-hp"):
        quiet = loud[n0 : n0 + nq] * 10 ** (-20 / 20)
        if case == "step-hp":
            quiet = sosfilt(butter(4, 1000, "highpass", fs=SR, output="sos"), quiet)
        played[n0 : n0 + nq] = quiet
    elif case == "gap":
        played[n0 : n0 + 2 * SR] = 0.0
    elif case == "nearsilent":
        # The 2026-12-10 skips: ~3 s of a soft track opening, -84..-52 dB,
        # between loud passages. Here the same music, scaled to -60 dBFS RMS.
        seg = loud[n0 : n0 + 3 * SR]
        played[n0 : n0 + 3 * SR] = seg * (10 ** (-60 / 20) / (np.sqrt(np.mean(seg**2)) + 1e-20))
    elif not case.startswith("slip"):
        raise ValueError(case)
    ref = played.copy()
    if case.startswith("slip"):
        k = int(int(case[4:]) * SR / 1000)  # "slip30" = 30 ms lost by the loopback
        ref = np.concatenate((played[:n0], played[n0 + k :], np.zeros(k)))
    mic = fftconvolve(played, h)[: played.size]
    if talk is not None:
        mic = mic + talk[: mic.size]
    else:
        mic = mic + rng.normal(0.0, 10 ** (-70 / 20), mic.size)
    return mic.astype(np.float32), ref.astype(np.float32), t0


SYN_CASES = ("step", "step-hp", "gap", "nearsilent", "slip15", "slip30", "slip200")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("clip", help="a live diagnostic clip (<base>.mic/.ref.wav + .json)")
    c.add_argument("base")
    c.add_argument("--event", action="append", default=[], help="NAME=HH:MM:SS")
    s = sub.add_parser("synthetic", help="plan cases built from a music-only take")
    s.add_argument("music", help="capture base: <base>.wav (mic) + <base>.ref.wav, music only")
    s.add_argument("--talk", help="capture base of a talk-only take (its <base>.wav)")
    s.add_argument("--case", action="append", choices=SYN_CASES)
    for p in (c, s):
        p.add_argument("--mode", action="append", choices=MODES)
        p.add_argument("--trace", action="store_true")
    args = ap.parse_args()
    modes = args.mode or list(MODES)

    if args.cmd == "clip":
        base = Path(args.base)
        mic = read_wav(Path(f"{base}.mic.wav"))
        ref = read_wav(Path(f"{base}.ref.wav"))
        events = clip_event_times(json.loads(Path(f"{base}.json").read_text()), args.event)
        freeze = [(t + FREEZE_S[0], t + FREEZE_S[1]) for _, t in events]
        runs = {m: run(mic, ref, m, freeze if m == "freeze" else None) for m in modes}
        print(f"clip {base}: {mic.size / SR:.0f} s; rollbacks per mode: "
              + ", ".join(f"{m} {total_rollbacks(r[2])}" for m, r in runs.items()))
        for name, t0 in events:
            print_event(f"{name} (clip {t0:.1f} s)",
                        {m: event_summary(r[1], r[2], t0) for m, r in runs.items()}, args.trace)
        return 0

    base = Path(args.music)
    mo_mic, mo_ref = read_wav(Path(f"{base}.wav")), read_wav(Path(f"{base}.ref.wav"))
    h = aec.cancel(mo_mic, mo_ref).impulse_response
    if h is None:
        raise SystemExit(f"{base}: the canceller never locked; no room response")
    talk = read_wav(Path(f"{args.talk}.wav")) if args.talk else None
    music = mo_ref[int(5 * SR):]  # skip the take's first seconds
    print(f"room: impulse response learned on {base.name} ({h.size} taps); "
          f"talk: {Path(args.talk).name if talk is not None else 'none'}")
    rng = np.random.default_rng(0)
    for case in args.case or SYN_CASES:
        for with_talk in ((False, True) if talk is not None else (False,)):
            mic, ref, t0 = build_synthetic(music, h, talk if with_talk else None, case, rng)
            freeze = [(t0 + FREEZE_S[0], t0 + FREEZE_S[1])]
            rows = {}
            for m in modes:
                _, filt, res = run(mic, ref, m, freeze if m == "freeze" else None)
                rows[m] = event_summary(filt, res, t0)
            print_event(f"{case}, {'talk' if with_talk else 'no talk'} (event at {t0:.0f} s)",
                        rows, args.trace)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
