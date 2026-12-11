# M12-10 — canceller: clean louder than the mic at song changes — plan (REQUIRES-REVIEW)

**Status:** plan and D1–D4 approved by the founder, 2026-12-11, as
recommended. Nothing is built yet.
Step 1 is offline analysis only. Step 2 changes `src/sensing/aec.py` and so
the clean stream, which certification, emotion, headcount and the `clean_*`
fields read: **published sensor semantics** (CLAUDE.md, REQUIRES-REVIEW).
The plan and the step 2 diff both need sign-off.

**What this is.** ROADMAP M12-10. For ~10–20 s after some song changes, the
canceller's output is **far louder than its input**: the "clean" stream
gains up to 17 dB of energy it didn't have. It's the canceller adding a
wrong echo estimate, not failing to remove a right one. RTR changes songs
every few minutes, so this recurs all evening. While it lasts, emotion and
headcount analyse a stream that is louder and *less* like the room than the
raw mic.

## The evidence (FIELD-NOTES 2026-12-10)

From the M12-09 group session's clip, log and frames:

| song change | material | live log | frames, raw − clean | lag / re-lock / dropouts |
|---|---|---|---|---|
| 22:47:34–44 (two skips) | loud hip-hop → quiet classical (ref −29.5 dBFS) → loud hip-hop (−8.2) | 22:47:40: **−14.6 dB**, coherence 0.009 | down to **−8.7 dB**, ~16 s clean louder | warnings at ~22:47:30/40; a 12 ms "shift" re-lock at 22:48:00 |
| 22:48:38 (pick) | hip-hop → hip-hop | normal | 1.4–2.4 dB | none |
| 22:54:20 | hip-hop → pop (*Dangerous*) | normal | 2.3–4.7 dB | none at the change |
| **23:01:18** | pop → quiet jazz piano trio, at 66 % | 23:01:20: **−17.0 dB** | down to **−8.3 dB**, ~8 s | **none: same lag, no re-lock, no warning, `lost=+0`** |

- **Offline does the same** on the clip: windows 70–80 s read −12.1 /
  −10.9 dB live and −14.5 / −15.9 dB offline. It's the algorithm, not the
  live path.
- **The 23:01:18 case rules out a reference slip as the only cause.** The
  alignment didn't move, and the canceller still added 17 dB.
- Both transients came where the music **jumped from loud to much quieter
  material**. The two changes between similar loud tracks had none.
- Smaller instances: a quiet passage in G1 (clip 260–280 s, reference −25
  to −17 dBFS) read −2.0 dB, live and offline alike.
- The divergence guard barely acted: **1 rollback in the 660 s clip.**

## The leading hypothesis (step 1 confirms or rules it out)

`MdfFilter.process` normalises the step in each frequency bin by
`self._pxx * self.P + reg`. `_pxx` is the smoothed power of **only the
newest** reference block (`X[0]`, τ ≈ 150 ms). But the gradient
`G = conj(X) * (step * E)` uses **all 13 partitions**, the last 208 ms of
reference. At a loud → quiet change:
- `_pxx` falls within ~150 ms;
- the older partitions still hold the loud music for up to 208 ms;
- `reg = REG_FRACTION * mean(_pxx)` falls with it, so there's no floor.

So the step grows as the reference quietens, and it multiplies loud past
spectra: the filter takes oversized steps and its taps inflate. When louder
material returns (the skip back to hip-hop), or when the quiet material's
own spectrum differs, `y = W·X` is far too large and `e = d − y` is louder
than `d`. The standard MDF normalises by the power summed over partitions,
which doesn't have this blind spot.

Two contributing suspects, also for step 1:
- **The divergence guard needs 32 *consecutive* blocks** with
  E(e) > 2·E(d). Talk makes the per-block ratio fluctuate, so the streak
  breaks and the guard rarely fires.
- **Recovery under talk is slow.** Adaptation is gated by per-bin
  coherence, which talk lowers, so an inflated filter is undone slowly.
  This may matter beyond song changes. An inflated filter that persists
  under heavy talk is one candidate for 11-21's minutes of clean-louder
  frames (5 people, four manual picks). That is not proven; the M12-09
  long run would show whether failures start at song changes.

## Step 1 — diagnose offline (no published change)

A new script, `scripts/m12_10_transients.py`. It drives the unchanged
`aec.StreamingCanceller` block by block and reads its state (no edit to
`aec.py`). Per block, through each transition:
- reference power in `X[0]` vs the mean over all partitions;
- `_pxx`, `reg`, and the median step size;
- filter norm ‖W‖ and the echo-peak tap;
- E(e) / E(d), the guard's streak counter, and snapshot / rollback events;
- tracker lag and coherence.

Run it on:
1. **The 2026-12-10 clip**, `data/captures/live-clip-20261210-224624`,
   around 70–100 s (the skips), 255–285 s (the quiet passage) and
   440–500 s (the change to *Dangerous*, as a no-transient control).
2. **Synthetic cases**, built from real 11-20 audio with a known
   impulse response:
   - (a) a loud → quiet → loud reference step, same path, no slip;
   - (b) a loud → silence gap → loud, as between tracks;
   - (c) 15–30 ms and 200 ms reference slips;
   - each with and without overlaid talk.

**Step 1 answers:** which mechanism produces the excess energy:
normalisation (the hypothesis), the guard's streak rule, slips, or
something else. Recorded in FIELD-NOTES before any fix is chosen.

## Step 2 — the fix (chosen on step 1's evidence)

Options, in the order I'd try them:

- **F1, normalise by the partition power (root cause if the hypothesis
  holds).** Step by the smoothed per-bin power **summed over all
  partitions**, as the standard MDF does, and give `reg` an absolute
  floor tied to the long-term reference power, not the instantaneous
  one. In steady music the summed power is ≈ P × the newest block's power,
  so steady-state behaviour should barely move. The regression set checks
  that.
- **F2, a guard that sees fluctuating divergence.** Count divergent blocks
  over a sliding window (e.g. a majority of the last 32) instead of a
  consecutive streak. The guard's constants are first-build choices
  (`aec.py` module docstring: "not calibration values yet, and change
  only with that evidence"), so any new value needs the replay evidence.
- **F3, a "never louder" output safety net (held in reserve).** Where the
  smoothed output energy exceeds the input's, emit the mic (crossfaded)
  instead of the error signal, and count it in `CancelResult` and the 10 s
  log line. A subtractive canceller is never right to add energy, and
  falling back to raw is the honest value (invariant 5). But it masks the
  cause, and switching streams can leave artefacts. **Only if F1 + F2
  leave clean-louder windows at transitions.**
- **Out of scope:** reference slips in general (M12-09); re-lock
  thresholds; `PARTITIONS`, `MU` and the tracker constants.

## Measurement protocol (acceptance; no target numbers)

Every step 2 candidate is replayed against the current code on:

| set | takes | why |
|---|---|---|
| Transitions | the 2026-12-10 clip; the synthetic cases (a)–(c) | where the defect is |
| Regression, group | 2026-11-20 G-MX-H32 / I32b / J32, H66, J66, H76, J76 | group talk, no song changes |
| Regression, alone | 2026-11-20 S-MX-* and S-MO-* (32 / 66 / 76 %) | reading and music only |
| Regression, ladder | 2026-10-09 T1–T3 MX / MO | the original M12-02 evaluation set |

**Measures**, per take, on the current code and on the candidate, with
`scripts/m12_09_clip_compare.py` (its
`--capture` mode for the captures):
- talk-proof music reduction and energy reduction (medians);
- the share of 5 s windows where clean is louder than the mic;
- on the transitions set: seconds of clean-louder after each transition,
  and the peak excess in dB.

**Pass rule** (pre-registered when this plan is approved):
- **regression sets:** per take, music and energy reduction medians within
  **1.2 dB** of the current code (the 11-20 group run-to-run spread,
  FIELD-NOTES 2026-11-21; the tolerance M12-09 used), and the clean-louder
  share **not higher**;
- **transitions set:** clean-louder seconds and peak excess **lower** than
  the current code at every transition. The numbers are reported; no target
  value is set;
- the M12 gate replays reproduce:
  - gate (a)'s harness (`m12_partf_replay.py --gate none`);
  - the 2026-11-20 session replay (`m12_session_replay.py`), whose Rule
    outcomes stay as recorded: M12-03 deferred, Rule 1c files, Rule 2
    switches;
- a `bench_headcount.py --fallback --cancel` row on JPad within run-to-run
  variance of the last gate (c) row (F1 adds a sum over partitions per
  block).

**Tests** (offline, fast): synthetic loud → quiet → loud and gap cases
through `StreamingCanceller`. They assert that output energy no longer
exceeds input by the margin current code shows; each test is written to
fail on the current code first. The existing aec tests stay green
unchanged.

**Live:** the fix is then covered by the D3 live check
(`docs/M12-CANCEL-DEFAULT-PLAN.md`, on `cancel-on-by-default`) before
any cancellation-by-default decision. That check reports frames'
clean-louder share within 20 s of each song change, and includes at least
two loud → quiet changes (a genre pick from Hip-Hop to Classical or Jazz).

## Decisions for the founder

- **D1. Diagnose before fixing.** **Recommended.** Step 1 is offline,
  changes nothing published, and needs no live session: the clip and the
  captures already hold the evidence.
- **D2. Fix order F1 → F2 → F3, with F3 only if needed.** **Recommended.**
  F1 is the textbook form of what the code approximates, so it fixes the
  likely cause with the least behaviour change elsewhere. F3 is a safety
  net that hides evidence, so it comes last.
- **D3. Sequencing with M12-09.** **Recommended: the M12-09 long run goes
  first, on today's code**, so its reading is about the canceller as it is.
  Step 1 can run now in parallel, since it's analysis only. The step 2
  diff merges after the long run. If the long run shows failures that
  start at song changes (L2), that evidence joins this item.
- **D4. The tolerance.** **Recommended: 1.2 dB**, as above. It is the
  nearest measured run-to-run variance for this room and path.

## Verification (Claude)

- `python -m pytest` green, offline, fast; the new tests fail on the
  current code first.
- The measurement protocol's table, before and after, in the FIELD-NOTES
  entry.
- The 2026-07-15 headcount replay is untouched (the raw path doesn't use
  the canceller); confirmed by running it.

## Step 1 result and amendment, 2026-12-11 (revised step 2 approved by the founder, 2026-12-11)

Step 1 ran (FIELD-NOTES 2026-12-11, offline). **The leading hypothesis is
ruled out**: the summed-partition measure stayed ~1, and normalising by it
(F1's first half) helped in no case and destabilised the clip (254
rollbacks). **The confirmed mechanism:** when the reference goes quiet but
not silent (a soft opening, a fade, a quiet passage, or quiet material
that starves some bins), `_pxx` falls ~37 dB. The coherence gate closes by
only ~13–17 dB, and `reg` falls with `_pxx`. So under talk the step runs
at ~100× normal, the filter inflates 15–150×, and the output is up to
25 dB louder than the input when the music returns. Exact silence is safe.
Slips are secondary. Freezing adaptation for long goes stale under talk.

**Revision of step 2, approved by the founder 2026-12-11.** The diff still
comes back for review:
- **F1 (revised): floor the normaliser at a fraction κ of the long-term
  reference power** (per bin, smoothed over seconds), in place of the
  summed-partition normalisation. It doesn't change behaviour when the
  music is steady, and it caps the step when the reference collapses. κ
  and the long-term time constant are new constants. Each is chosen by a
  sweep on the measurement protocol's sets: e.g. κ ∈ {0.01, 0.03, 0.1, 0.3}
  and τ ∈ {2, 5, 10} s, with the pass rule unchanged. The provenance goes
  at the definition.
- **F2** judged afterwards, on the milder residual (the quiet passage's
  guard never fired).
- **F3** unchanged, in reserve.
- The synthetic `nearsilent` and `step-hp` cases join the transitions set.
