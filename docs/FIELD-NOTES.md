# Field notes — live sessions

Informal, non-gating observations from running RTR in real environments.
The gates live in the milestone test plans; this file records what the
tool did in the wild, what the logs captured, and which hypotheses that
raises. Newest session first.

## 2026-12-24 (offline, M13-02 stage 1) — on JPad's mic, the upper quartile of voice distances separates the founder alone from a group of four on all 45 takes; the cut is fixed at 0.891 for stage 2

**What this was.** Stage 1 of `docs/M13-02-PLAN.md`: can "alone or not" be read
from how different the last 90 s of voice segments are from each other?
`scripts/m13_alone_or_not.py`, with its take list and stop rule, was committed
(`7692db1`) before it saw a recording. Offline, nothing under `src/` changed.
Config: `Config()` defaults, equal to JPad's `.env` here; canceller as on `main`.
Every music take locked, so none was left out. Each take's value is the median of
its buffers; the medians that finding 2 below recorded come out the same.

| takes | n | buffers | **upper quartile** | median distance |
|---|---|---|---|---|
| founder alone, no music | 16 | 160 | 0.56–0.73 | 0.50–0.64 |
| founder alone, over music, cancelled | 18 | 233 | 0.68–0.81 | 0.61–0.74 |
| four people, no music | 2 | 28 | 0.97–0.98 | 0.90–0.91 |
| four people, over music, cancelled | 9 | 93 | 0.97–1.01 | 0.90–0.94 |

**Stop rule: go.** The highest alone take is 10-26 S-MX-J76 at 0.809 and the
lowest group take is 11-20 G-MX-H66 at 0.973. **The cut for stage 2 is halfway,
0.8913, and is not moved after this.**

- Buffer by buffer, 0 of 393 alone buffers are over the cut (highest 0.821), and
  3 of 121 group buffers are under it, all in the last 30 s of G-C1.
- **Our own music pushes one person up.** Without music the founder reads
  0.56–0.73; over 76 % music, up to 0.81. That is the thin side of the margin, and
  the likeliest place for stage 2 to fail.
- The live canceller's own output agrees: on the 12-10 clip (four people, music),
  0 of 43 buffers are under the cut.

**It doesn't carry over to another mic.** On the 07-15 voice memo, buffers ending
by 551 s, probably the founder alone, read 0.77–0.94, and 24 % are over this cut.
The two-person part (from 581 s) reads 0.93–1.01, all over it. That is the only
look at a pair so far, on the wrong mic.

**What this doesn't show.** One solo voice and one group, so the gap may be the
founder's voice and not "alone". No pair on JPad's mic, which is the hard case.
Stage 1 could only stop the idea, not pass it.

**Next:** stage 2, new voices recorded by the founder, under the rule already
approved. Its run sheet comes first.

## 2026-12-24 (offline, M13-04) — the activity term makes energy worse at telling a group from one reader; both replacements fail; the rule says drop it

**What this was.** The comparison in `docs/M13-04-PLAN.md`, run by
`scripts/m13_activity_compare.py`, which was committed (`835db21`) before it saw
a recording. 30 existing JPad takes and three session logs. Offline, nothing
under `src/` changed. Config: `Config()` defaults, equal to JPad's `.env` here.

**The checks on the script pass.** With today's term and three-term energy it
gives the recorded volume-step shares (S-VS-Ib 0.000, G-VS-I 0.700). On the three
logs it reproduces every logged `energy` and `clean_energy` within 0.001, and the
trend on 99 % of frames.

Medians over raw 5 s windows:

| | shipped, onsets/s | movement, dB | fixed onsets/s |
|---|---|---|---|
| white noise, −60 and −20 dBFS | 2.00 | 1.20 | 0.00 |
| quiet stretches (18 takes, 245 s) | — | 3.19 | 1.49 |
| 10-09 C1 / C4, reading | 1.70 / 1.80 | 6.10 / 5.83 | 3.20 / 3.20 |
| 10-09 C3, animated | 1.80 | 5.93 | 3.40 |
| 11-20 S-C1 / S-C2, reading | 1.80 / 2.00 | 7.39 / 8.17 | 3.60 / 3.80 |
| 11-20 G-C1 / G-C2, four people | 1.60 / 1.60 | 6.33 / 6.16 | 3.60 / 3.60 |

How well energy separates lively from calm (0.5 = not at all, 1 = always):

| day | shipped | **drop** | movement | fixed onsets |
|---|---|---|---|---|
| 10-09, animated vs reading | 0.999 | 1.000 | 0.993 | 0.999 |
| 11-20, four people vs reading | **0.526** | **0.711** | 0.703 | 0.713 |

**Against the rule:**

| condition | movement | fixed onsets |
|---|---|---|
| 1. quiet reads low | holds | holds |
| 2. lively reads higher | **fails** (both days) | **fails** (11-20) |
| 3. beats Drop, 95 % interval above zero | **fails**: −0.007 (−0.022 to 0.000); −0.007 (−0.018 to −0.001) | **fails**: −0.001 (−0.003 to 0.000); +0.003 (−0.008 to +0.011) |
| 4. no harm on a volume step | holds | holds |

Neither passes. Drop meets condition 4 (`clean_trend` rising after the step 0.000
/ 0.667 / 0.000, shipped 0.000 / 0.633 / 0.000) and isn't worse than Shipped: the
difference is +0.001 (0.000 to 0.004) on 10-09 and **+0.185 (0.132 to 0.271)** on
11-20. **Outcome: a change plan for Drop**, `docs/M13-04-DROP-PLAN.md`.

**What it shows.**

- **The term doesn't only carry nothing, it points the wrong way.** It reads lower
  on four people (1.60) than on one reader (1.80–2.00). With it, energy told the
  11-20 group from the reader no better than a coin toss.
- **Both replacements have the same fault in milder form.** They tell talk from
  noise, but one reader reads as active as four people or more. Overlapping
  voices filling each other's gaps would do that; it wasn't tested.
- Music alone after the canceller stays under talk on movement (3.2–4.2 dB
  against 5.8 and up) but overlaps it on fixed onsets (2.0–3.4 per second
  against 3.2 and up).

**Dropping it on the logged sessions** (the other weights divided by 0.80):

| session | `energy`, median change | `clean_trend` stable (M8: `trend`) | rulebook picks | emissions identical in time, cell and action |
|---|---|---|---|---|
| 12-10, 4 people | +0.029 | 0.627 → 0.578 | 30 → 30 | 29 of 34 |
| 12-18, 4 people | −0.005 | 0.751 → 0.685 | 24 → 24 | 42 of 43 |
| M8 smoke, 1 person | +0.031 | 0.805 → 0.777 | 18 → 18 | 17 of 20 |

The last two columns are the shipped Mapper on the logged frames; that report was
added to the script after the rule was read, and isn't part of the rule. Slopes
grow, because the remaining weights do, so the trend is `stable` a little
less often against the same 0.10/min threshold.

**Limits.** One reader, one animated take, one group of four. The 10-09 day was at
the ceiling for every version, so no replacement could have passed condition 3
there; that didn't decide it, because both also failed on 11-20. 0.711 is still a
modest separation. 12-18's stream was the blown-up canceller's.

## 2026-12-24 (offline, M13-03) — pauses in the window pull valence and arousal down on every no-music take; speech-only input doesn't pass the rule set in advance, so the input stays

**What this was.** The measurement M13-03 asks for: `scripts/layer_review_survey.py
pauses` on all 18 no-music recordings from JPad and the 07-15 voice memo.
Offline, nothing under `src/` changed. Up to 40 non-overlapping 5 s windows a
take, each read as shipped and with only its certified speech (raw mic, 0.5
threshold, the engine's 20 % gate). 10-26 S-C1 stops at 178 s, before its chime.
Results are raw model output, before the EMAs. The six 09-06 recordings were
left out of the first run by mistake and added after its result was seen; both
sets are below, and the outcome is the same.

"Slope" is the shift for a window that would be all pause; a window that is
10 % paused moves by a tenth of it. V = valence, A = arousal.

| take | windows | paused share (median) | V slope (se) | A slope (se) | room tone added: V | extra joins: V | V scatter (sd), shipped / speech only |
|---|---|---|---|---|---|---|---|
| 09-06, centre of room | 17 | 0.06 | −0.37 (0.19) | −0.33 (0.11) | −0.16 | +0.03 | 0.266 / 0.291 |
| 09-06, wall and corner | 17 | 0.10 | −0.02 (0.15) | −0.12 (0.07) | −0.13 | +0.10 | 0.293 / 0.269 |
| 09-06, centre, still | 17 | 0.06 | −0.45 (0.13) | −0.26 (0.11) | −0.09 | −0.04 | 0.186 / 0.186 |
| 09-06, natural speech | 17 | 0.09 | −0.32 (0.15) | −0.26 (0.04) | −0.15 | +0.01 | 0.275 / 0.301 |
| 09-06, beside the dashboard | 18 | 0.06 | −0.47 (0.14) | −0.46 (0.08) | −0.10 | +0.02 | 0.303 / 0.294 |
| 09-06, natural, 4 min | 40 | 0.16 | −0.32 (0.05) | −0.39 (0.03) | −0.15 | +0.07 | 0.345 / 0.345 |
| 10-09 C1, reading | 35 | 0.14 | −0.55 (0.05) | −0.39 (0.04) | −0.13 | +0.15 | 0.150 / 0.171 |
| 10-09 C2, far | 35 | 0.17 | −0.62 (0.10) | −0.54 (0.06) | −0.10 | −0.04 | 0.181 / 0.207 |
| 10-09 C3, animated | 36 | 0.06 | −0.52 (0.20) | −0.32 (0.06) | +0.16 | +0.15 | 0.421 / 0.436 |
| 10-09 C4, reading | 35 | 0.10 | −0.59 (0.07) | −0.52 (0.05) | −0.09 | +0.12 | 0.148 / 0.156 |
| 10-26 S-C1 (to 178 s) | 30 | 0.13 | −0.42 (0.03) | −0.34 (0.04) | −0.22 | +0.08 | 0.166 / 0.139 |
| 10-26 S-C1b-far | 40 | 0.12 | −0.40 (0.05) | −0.32 (0.04) | −0.15 | −0.04 | 0.138 / 0.146 |
| 10-26 S-C1b | 40 | 0.10 | −0.38 (0.05) | −0.39 (0.04) | −0.10 | −0.03 | 0.138 / 0.138 |
| 10-26 S-C2 | 39 | 0.11 | −0.49 (0.04) | −0.41 (0.04) | −0.18 | −0.05 | 0.106 / 0.105 |
| 11-20 S-C1 | 39 | 0.15 | −0.60 (0.03) | −0.42 (0.03) | −0.23 | +0.08 | 0.189 / 0.202 |
| 11-20 S-C2 | 39 | 0.15 | −0.39 (0.05) | −0.42 (0.03) | −0.13 | +0.11 | 0.180 / 0.190 |
| 11-20 G-C1, 4 people | 39 | 0.08 | −0.46 (0.09) | −0.34 (0.06) | −0.21 | −0.09 | 0.322 / 0.331 |
| 11-20 G-C2, 4 people | 40 | 0.13 | −0.31 (0.07) | −0.33 (0.04) | −0.14 | +0.04 | 0.245 / 0.235 |
| 07-15 voice memo | 40 | 0.19 | −0.24 (0.07) | −0.16 (0.05) | −0.09 | −0.07 | 0.324 / 0.319 |

**Against the rule** (written into the script before the first run):

| | needed | all 19 | first 13 | |
|---|---|---|---|---|
| 1 | mean V slope more than 2 se from zero | −0.417 (se 0.033), negative on 19 of 19 | −0.460 (0.033), 13 of 13 | holds |
| 2 | room tone moves V more than joins and length do | −0.125 against +0.031 and +0.034 | −0.123 against +0.031 and +0.037 | holds |
| 3 | speech-only V scatters no more than shipped | 0.0044 **more** (se 0.0035) | 0.0051 more (0.0038) | **fails** |

**So M13-03 gets no change plan and the input stays as it is.** Part 3 fails by
less than 2 se, and the rule made no allowance for noise. It is applied as
written.

**What it shows.**

- **The pull is real, and arousal has it too** (slope −0.355, se 0.024, 19 of
  19). Finding 5 of the review entry below, on three takes, saw a clear effect
  on one. This larger, paired measurement replaces that reading.
- **It is small at the pauses these takes have.** Mean shift −0.048 V and
  −0.044 A, against a window-to-window scatter of 0.11–0.42 in V. About 13 % of
  raw windows land in another ±0.25 band on V, and 10 % on A.
- **Speech-only isn't clean either.** Extra joins alone moved V by up to 0.15 on
  a take (C3 +0.15, C1 +0.15), as much as room tone did there. They push up on
  average, the same way as removing the pauses, so part of the slope may be the
  joins and not the pauses.
- On C3 room tone moved V **up** (+0.16) while the slope is negative, so the pull
  is not one fixed offset that could be subtracted.

**What this doesn't show.** Which input is right: there are no mood labels here.
And nothing over music: in the live logs the emotion confidence, which is the
speech share when no music correction applies, has a median of 0.60–0.78 and a
10th percentile as low as 0.28. Those windows are paused more than these takes,
and what fills their pauses is what the canceller leaves, not room tone.

**What would reopen it:** takes with known mood, so the two inputs can be scored
and not only compared.

## 2026-12-24 (offline) — RoomState layer review: in the 12-10 group session most `solo` readings are the estimator's fallback, at high confidence; the activity term reads noise and talk alike; non-speech in the window can move valence

**What this was.** A review of the headcount, emotion and energy layers, and of
the mapper that reads them, on existing recordings and logs (founder's
request). Offline: no mic, no session, no change under `src/`. Every number is
from `scripts/layer_review_survey.py`; the subcommand is named in brackets.
Config mirrored: `Config()` defaults, which equal JPad's `.env` for headcount;
raw mic at the 0.5 threshold for the no-music takes; the `aec.cancel` stream at
0.75, from first lock, for the over-music takes (canceller as on `main`,
without M12-10 step 2).

**1. `solo` is often a fallback, not a count [`frames`, `buffer`].** The
estimator computes `raw = max(len(passing), 1)`. When no cluster holds 10 % of
the buffered speech, raw is 1 and fragmentation 1.0, and the reading is
published like any counted solo. Frames with a headcount reading ≤ 5 s old:

| session | people | fresh frames | `solo` frames | of those, fallback | confidence of fallback `solo` (median) |
|---|---|---|---|---|---|
| 2026-12-10 group | 4 | 496 | 418 | **73 %** | **0.66** |
| 2026-12-18 long run | 4 | 329 | 189 | 42 % | 0.72 |
| 2026-10-09 M8 smoke | 1 | 295 | 183 | 1 % | 0.03 |

12-18's stream was the blown-up canceller's (entry below), so 12-10 is the
clean evidence. The replayed controls agree on the second group take only:

| take | people | buckets | from 60 s: fallback | fragmentation | confidence |
|---|---|---|---|---|---|
| 11-20 G-C1 | 4 | solo 24, pair 74 | 0.00 | 0.74 | 0.74 |
| 11-20 G-C2 | 4 | solo 61, pair 17, `3` 20 | **0.59** | 1.00 | 0.79 |
| 11-20 S-C1 | 1 | solo 98 | 0.00 | 0.00 | 0.40 |
| 10-26 S-C2 | 1 | solo 98 | 0.00 | 0.03 | 0.59 |
| 10-09 C3 (animated) | 1 | solo 55, pair 33 | 0.00 | 0.01 | 0.50 |

- G-C1's histogram equals the 2026-11-20 session replay's, so the script
  follows the same path.
- **Confidence runs backwards**: 0.74–0.79 on four people read as one or two,
  0.40–0.59 on one person read right. The 2026-09-06 addendum 2 saw this on
  three windows. The cause it named holds here: `separation` is defined, and
  good, exactly when a voice splits; a lone cluster earns 0.4 at most.
- **What-if [`mapper`]:** if fallback frames carried a confidence under the
  mapper's 0.35 guard, 12-10 would have made **13 rulebook recommendations
  instead of 30** (12-18: 16 instead of 24; M8: 18, unchanged). Lowering the
  confidence is therefore a DJ behaviour change, not a labelling fix.

**2. How far apart the voices are carries more than the count does
[`distance`].** Median pairwise cosine distance between non-overlapping
certified segments in a 90 s buffer:

| takes | people | per-buffer range |
|---|---|---|
| JPad, no music: 10 takes, 3 rooms, near and off-mark | 1 | 0.48–0.65 |
| JPad, 11-20 over music, 32 % (H) | 1 | 0.62–0.66 |
| JPad, 11-20 over music, 66/76 % (H, H, I, J) | 1 | 0.62–**0.73** |
| JPad, 11-20 G-C1, G-C2 | 4 | **0.75**–0.93 |
| JPad, 11-20 over music, 66 % (H, I, J) | 4 | 0.88–0.96 |
| 07-15 voice memo, buffers ending ≤ 551 s | probably 1 | **0.70–0.87** |
| 07-15 voice memo, buffers ending ≥ 581 s | 2 | 0.86–0.94 |

- On JPad's mic, one person and four don't overlap, with or without distance
  from the laptop. The margin over vocal music is 0.02.
- **It does not carry over to the 07-15 recording.** That session began with
  the founder alone (phases 1 and 2), and those minutes already read 0.70–0.87.
  The phase boundary was never logged: "probably 1" is inferred from the test
  plan's order and from the distance and level stepping up together at
  ~550–580 s. Different mic, and an AAC voice memo.
- It separates "alone" from "not alone" at best. Two people (0.86–0.94) read
  like four.
- Every JPad solo take is the founder's voice, and there is one group of four.
  **No threshold is proposed from this data.**

**3. The buffer counts the same audio about three times [`buffer`].** 5 s
windows every 2 s, cut with 50 % overlap, credit 193–264 s of "speech" from
69–83 s of distinct audio in the last 90 s. Under continuous talk the
200-segment cap binds (73–77 % of updates on C3 and 10-26 S-C2), so the
horizon is shorter than the configured 90 s. Embedding mostly new audio only
(`--dedup`) moved the group takes a little (G-C1 solo 24 → 12; G-C2 fallback
0.59 → 0.41, with `4` appearing 7 times) and S-C1 not at all. It doesn't fix
the undercount.

**4. The activity term doesn't measure activity [`activity`].** Median
onsets/s: white noise 2.00 at −60 and at −20 dBFS; one person 1.70–1.80; four
people talking 1.60; vocal hip-hop alone 2.00; jazz alone 1.60. The onset
threshold is the window's own mean + 1.5 sd of flux, so it adapts to whatever
is there. It carries 0.20 of `energy_score`. Share of the energy variance in
the logs [`frames`]: speech ratio 0.51 / 0.83 / 0.56 (12-10 / 12-18 / M8),
activity 0.15 / 0.05 / 0.11.

**5. Non-speech inside the window can move valence [`emotion`].** The model
gets the whole 5 s window once 20 % of it is speech, and mean-pools it.

| take | shipped V / A | speech only V / A | 2.5 s of own room tone in front of 2.5 s of speech shifts V / A (sd, n = 8) |
|---|---|---|---|
| 10-09 C1, calm reading | −0.04 / −0.24 | +0.04 / −0.17 | −0.138 / −0.044 (0.044 / 0.036) |
| 10-09 C3, animated | +0.13 / +0.24 | +0.04 / +0.24 | +0.040 / +0.054 (0.144 / 0.079) |
| 11-20 G-C1, 4 people | −0.07 / −0.05 | −0.06 / +0.02 | −0.156 / −0.034 (0.160 / 0.054) |

Only C1's shift is clear of its spread; G-C1's is as large as its sd. Against
band edges of ±0.25 it matters where it is real. The layer works on the axis
that can be checked: arousal separates the founder's calm reading (−0.24) from
animated talk (+0.24). There is no ground truth for valence in this data.

**6. Checked and left alone [`mapper`].** The mapper re-emits on mood, bucket
or action, while the rulebook keys on the ±0.25 bands, so a cell can change
without a new recommendation. On three logged sessions the standing
recommendation sat in another cell for 14 s at most. Not worth a change.

**What this doesn't show.** How often fallback happens at a real party beyond
these two group sessions; anything about other voices; which emotion input is
*right*; any effect on DJ outcomes.

**Next.** Filed as ROADMAP M13-01 to M13-04; the plan for the first is
`docs/M13-01-PLAN.md`. All four change published values, so each needs its plan
and diff reviewed.

## 2026-12-18 (night, live, 4 people) — M12-09 long run: a quiet-song blow-up held the canceller wrong for 22 minutes, with no slip, and only a reference slip ended it; coverage 268 of 270

**What this was.** The run sheet `docs/LIVE-SESSION-M12-09-LONG.md`
(approved 2026-12-11), on `main` @ `2f7ef2a`. Preflight B (Claude): clean
tree matching `origin/main`; 457 tests pass; `audio.py` has
`DIAG_REF_DELAY_S`; nothing on :8000 and no dashboard process; `.env` has
no `RTR_PLAYBACK_REFERENCE_*` / `_CANCEL_*` / `RTR_DEBUG_*` lines and no
rescue flag; `python -m dashboard` imports; `record_frames.py --help` runs;
no log or frame name for the date was taken. **The founder started and
stopped everything** in their own PowerShell windows, with reference on,
cancellation on and `RTR_DEBUG_CANCEL_CLIP_S=0` (no audio saved). Claude
confirmed by process creation time and command line that the process on
:8000 was the one just started, each time (FIELD-NOTES 2026-09-06). Claude
started nothing. Note: `main` did **not** yet carry the M12-10 step 2 floor
fix (approved 2026-12-11, not built), so this is the canceller of 12-10.

**Conditions.**

| setting | value |
|---|---|
| Room / spot | founder's apartment (spot not otherwise noted) |
| People | 4 (founder's count; initials and changes not recorded) |
| Seating | ~1.5 m from the laptop |
| Windows volume | 32 % (no changes reported) |
| Mic input | **44 %** (founder, after the run). The operating condition and 12-10 were 34 %, so the mic ran ~10 points hotter than on 12-10. Cause unknown (it was also found drifted, at 68 %, on 2026-11-20). Not a calibration change; a difference from 12-10 to keep in mind when comparing the two |
| Dolby Atmos | on |
| Spotify | on the laptop from ~23:01:30 (see deviation 1) |
| Power / apps | plugged in; Google Chrome open |
| Other sound | none reported |

**Files (kept under `data/`, not committed; CLAUDE.md recording policy):**
- `data/sessions/live-2026-12-18-m12-09-long-a.log`: launch A,
  22:58:46–23:31:54;
- `data/sessions/live-2026-12-18-m12-09-long-b.log`: the failed first
  launch B (bind error only; deviation 3);
- `data/sessions/live-2026-12-18-m12-09-long-b2.log`: launch B2,
  23:33:31–23:49:06;
- `data/sessions/live-2026-12-18-m12-09-long.frames.jsonl`: 1378 state
  frames, 22:58:56–23:49:04, with a gap 23:29:20–23:36:16 (recorder
  stopped for the relaunch).

**Events** (founder's times, checked against the logs):

| time | event |
|---|---|
| 22:58:46 | launch A; Spotify playing, but on the Amazon device (`…_amzn_2`), so the reference read `silent` |
| ~23:01:30 | founder moved Spotify to the laptop; first music report 23:01:34 |
| 23:02:44 | first lock (lag 2103) |
| 23:07:03 | **RTR's own pick crossed into Mozart, Piano Concerto No. 23, II. Adagio** (cell `('solo','low','mid')`); reference −27 dBFS |
| ~23:08:30 | founder and guests heard the music "stop by itself"; nobody touched Spotify. Spotify reported playing throughout and the reference read −19 to −15 dBFS: almost certainly the Adagio's soft solo-piano passage lost under talk at 32 %, not a stop |
| 23:09:13 | genre pick, Hip-Hop / mid (override written 23:09:13, `play` 23:09:14) |
| 23:19:05 | **accidental** "good call" annotation (founder); to be excluded from any rate, the line is not edited |
| 23:19:10 | genre pick, Hip-Hop / mid (the sheet asked for another genre here) |
| ~23:22 | founder closed the windows, but launch A and the recorder kept running (deviation 3) |
| 23:29:33 | launch B failed: `[Errno 10048]` on :8000, held by launch A |
| 23:31:54 | launch A actually stopped (`Ctrl+C`) |
| 23:33:31 | launch B2, music playing; first music report 23:33:44, first lock 23:33:54 (lag 398) |
| 23:36:16 | recorder restarted |
| 23:43:03 | genre pick, Hip-Hop / mid |
| 23:49:06 | stop (`^C` in the B2 log). The founder reported 23:59; both files end at 23:49:06 |

**Deviations.**
1. *Spotify on the wrong device at launch A*, as on 12-10. The first 15
   reports are `silent` and outside the measure. Launch B2 is the clean
   "music already playing at launch" case.
2. *Short run.* ~49 minutes of the 60 planned (33 + 15.5), because of the
   relaunch trouble and an early stop.
3. *The relaunch.* Closing the PowerShell windows at ~23:22 did not stop
   `cmd /c … python -m dashboard` or the recorder. The first launch B then
   failed to bind and the browser kept showing launch A. Launch B2 used a
   new log name, so nothing was overwritten. **Lesson for run sheets:** the
   relaunch step needs a Claude check that :8000 is free and no dashboard
   process is left before the new launch, and `Ctrl+C`, not closing the
   window, as the stop.

**The pre-registered reading (section G).** Definitions as in the sheet:
a bad report is a music report that is not locked or ≤ 0.5 dB; an
unrecovered run is ≥ 6 consecutive bad reports outside a first-lock window.

| | launch A | launch B2 | 12-10 (same rules, for comparison) |
|---|---|---|---|
| music reports outside first-lock window | 176 | 92 | 109 |
| bad reports | 154 (88 %) | 41 (45 %) | 9 (8 %) |
| first lock | 70 s | 10 s | 110 s |
| longest bad run | **131 (21 min 50 s)** | 8 (80 s) | 2 |
| unrecovered runs | 3: 23:05:34 (7, median 0.3 dB); **23:08:34–23:30:14 (131, median −15.3 dB, min −30.6)**; 23:30:54–23:31:54 (7, median −6.4, still running at stop) | 1: 23:37:24–23:38:34 (8, median −0.2 dB) | 0 |
| slip episodes (excl. first lock) | 2 (resets at 23:27:44, 23:28:14) | 5 (shifts and one reset; recovery 0–20 s each) | 7 |
| reports ≤ −10 dB | 116 | 2 | 2 |
| median reduction, good reports only | 1.1 dB | 1.4 dB | 3.7 dB |

- **Coverage: 268 music reports outside first-lock windows (rule: ≥ 270),
  7 slip episodes (rule: ≥ 5).** Short by 2 reports (20 s), because the
  run stopped at 23:49.
- **Unrecovered runs: 4**, one of them 22 minutes long. Every first lock
  ≤ 180 s.
- **Fallback:** none (`playback cancellation off` never logged); no crash.

**Reading: inconclusive by the letter of section G (coverage 268 < 270),
with L2 evidence in hand.** The sheet says "Conclusive only with ≥ 270
music reports"; the thresholds are pre-registered and are not moved here.
The coverage rule exists so that a short, quiet run can't pass as L1; this
run instead observed what L2 describes, at ten times the 60 s threshold.
**Founder's decision (2026-12-19): inconclusive.** The run wasn't executed
as specified (short, a messy relaunch, Spotify on the wrong device, the
mic at 44 %), so the long run is to be **run again**. This session's data
is kept as evidence, and its 22-minute failure stands as an observation.
L1 is not available, and `cancel-on-by-default` stays parked.

**The 22-minute failure, in detail.**
- **Trigger: a loud → quiet song change under talk.** At 23:07:03 RTR's
  own next-up, a Mozart Adagio, crossed the boundary; that report read
  **−24.0 dB** at reference −27.3 dBFS, coherence 0.04. Four of the next
  seven reports were negative, and from 23:08:34 every report was. This is
  the M12-10 mechanism (FIELD-NOTES 2026-12-11: a near-silent reference
  under talk inflates the filter).
- **It did not recover.** For 22 minutes the canceller stayed `locked` at
  the same lag (2103), with no re-lock, reset or resync. The reduction got
  *worse*, not better: −11 to −20 dB through 23:20, then −25 to −30 dB
  from 23:21:34, while the music was loud (reference −7 to −12 dBFS) and
  coherence was often high (0.6–0.89). Two genre picks (23:09, 23:19) and
  several song changes didn't clear it.
- **No reference dropout during it.** The log's 41 "data discontinuity"
  warnings fall at 23:01 (6, the device switch), then **none between
  23:08:34 and 23:27:10**. The failure was neither started nor sustained by
  a slip.
- **A slip ended it.** A burst of 25 discontinuity warnings at
  23:27:10–23:27:26 moved the reference (`lost=−156 ms`); the canceller
  reset at 23:27:44 (lag −617), 23:28:14 (−6) and 23:28:24 (−364), and the
  reduction climbed back over ~2 minutes: −13.3, −0.9 … −11 … −1.4, then
  +2.9 dB at 23:30:24. It went negative again from 23:30:54 (−6, then −22
  dB at 23:31:44) and was still bad when launch A stopped.
- **Frames agree.** Raw − clean median per 10 minutes: 23:00 0.0 dB (30 %
  clean louder); **23:10 −14.3 dB (100 % clean louder); 23:20 −17.0 dB
  (100 %)**; 23:30 0.3 dB (31 %); 23:40 0.9 dB (16 %). 11-21's medians were
  0.1 and 0.5 dB with 31 % clean louder; this run's 23:10–23:30 is far
  worse than anything 11-21 recorded.

**Launch B2.** Locked in 10 s with music playing (the condition 11-21 had
and the sheet wanted measured). Song changes at 23:37:24 and 23:39:54 each
gave one deep report (−26.9, −21.9 dB) followed by 60–80 s of ~0 dB with
coherence near zero; the first of these is B2's one unrecovered run, which
ended at a lag shift (23:38:54). The lag wandered across ~1200 samples
(398 → 558 → 1027 → 534 → 990 → 1559 → 1174 → 540) in 15 minutes; launch A
held 2103 for 25 minutes, and 12-10 sat at −2008 to −5446. 33 discontinuity
warnings in 15.5 min (2.1 / min; bursts at 23:33:34, 23:39:44, 23:43:06),
against A's 1.3 / min and 12-10's 1.7 / min.

**Headcount (M12-07 evidence).** With 4 people talking: `solo` 77 % of
frames, `pair` 17 %, `3` 5 %. RTR's cells were `solo` or `pair` for almost
every pick, and it queued low-energy jazz and two slow Mozart movements
(K. 488 II, then K. 622 II at 23:41:43). **The undercount and the
canceller failure feed each other**: the undercount picks quiet tracks,
the quiet tracks trigger the blow-up, and the blown-up clean stream is
what headcount then listens to.

**Reported, not decided on.**
- **Differences from 12-10**, any of which could contribute to the 88 % /
  45 % vs 8 % bad-report gap; none is attributed: mic input 44 % vs 34 %;
  plugged in (Chrome open) vs on battery with a few apps; RTR's own quiet
  jazz and classical picks vs 12-10's founder-driven picks and skips.
- `lost=` read −156 ms at the 23:27 burst, and summed to −99 ms (A) and
  −50 ms (B2): it still runs negative through bursts, as on 12-10.
- Song-change transients: every loud → quiet change logged (23:07:03,
  23:37:24, 23:39:54) gave a ≤ −20 dB report.
- The dashboard's playback cache showed the Amazon device for a while after
  the switch in Claude's first spot check; the recorded frames show the
  laptop from 23:01:34, so that was a stale frame read, not a playback bug.

**What it means.**
1. **M12-10's blow-up does not wear off.** Step 1 (offline) measured
   10–20 s transients on the 12-10 clip; live tonight one lasted 22 minutes
   and deepened. The filter's divergence guard never fired. M12-10 step 2
   (floor the step normaliser) is now the first thing to build, and its
   acceptance should include **persistence**: a long loud → quiet case under
   talk, not just the transient's peak.
2. **This is a credible mechanism for 2026-11-21** (minutes of clean-louder
   frames with no attributable cause): an inflated filter that holds until
   a slip happens to reset it. Still unproven for 11-21, whose frames were
   never saved.
3. **Slips are not the problem M12-09 assumed; tonight one was the only
   cure.** A recovery mechanism that doesn't depend on a lucky slip (e.g.
   resetting a filter whose output stays louder than its input) is a
   candidate for the fix proposal, on top of step 2.
4. **The music RTR picks matters to the canceller.** Quiet classical and
   sparse jazz are exactly the material that breaks it, and the headcount
   undercount steers RTR towards them.

**Next.** Re-run the long run (founder, 2026-12-19). M12-10 step 2
(approved 2026-12-11) has **not been built**: no branch or commit exists,
and `aec.py` on `main` has no long-term floor. Whether the re-run comes
before or after step 2 is the founder's call. `cancel-on-by-default` stays
parked; M9-08 is still open.

## 2026-12-11 (offline) — M12-10 step 1: the canceller blows up on a near-silent reference under talk; the plan's partition hypothesis is ruled out

**What this was.** Step 1 of `docs/M12-10-PLAN.md` (approved 2026-12-11):
offline diagnosis, with no change to `aec.py`. The new script
`scripts/m12_10_transients.py` drives the production `StreamingCanceller`
with an instrumented copy of `MdfFilter.process`. A test pins its `current`
mode bit-identical to `aec.cancel`. It records the filter's state at
every block and runs two counterfactuals inside the script:
- `sumnorm`: the step normalised by the summed partition power (the plan's
  F1 form);
- `freeze`: adaptation paused for 20 s from each event.

Data: the 2026-12-10 clip (`live-clip-20261210-224624`), and synthetic
cases built from real audio. The room is the impulse response learned on
2026-11-20 S-MO-H32. The talk is 2026-11-20 G-C1, group talk only (its
reference is all zeros). The event is at 60 s.

**The clip** (excess = E(out) / E(in) per 0.5 s; |W| = filter norm):

| event | mode | s louder (of 25) | peak excess | \|W\| peak / before |
|---|---|---|---|---|
| skips 22:47:34 | current | 11.0 | **24.4 dB** | **150×** |
| | sumnorm | 9.0 | 37.0 dB | 57× |
| | freeze | 15.0 | 2.8 dB | 1.2× |
| quiet passage 22:50:39 | current | 12.0 | 5.3 dB | 2.8× |
| | sumnorm | 14.0 | 8.0 dB | 3.0× |
| | freeze | **0.0** | 0.0 dB | 1.1× |
| pick 22:48:38 (control) | current | 3.0 | 3.2 dB | 1.3× |
| *Dangerous* 22:54:20 (control) | current | 2.0 | 3.8 dB | 1.1× |
| | sumnorm | 25.0 | 56.9 dB | 1.0× |
| | freeze | 6.0 | 14.2 dB | 1.0× |

Rollbacks over the whole clip: current 1, sumnorm **254**, freeze 3.

**At the skips, block by block.** The reference was **exact digital
silence** for ~2.5 s (the filter passes that through, by design). Then
came ~3 s of **near-silent, non-zero** reference, −84 to −52 dB: the soft
start of the next track. During those seconds |W| went 1.7 → **239**.
When normal music returned (−27 dB), the output was 24 dB louder than the
input until the guard rolled back (~1 s). A milder residual followed for
~5 s. The quiet passage is the same at a smaller scale: the reference dips
to −34…−40 dB, |W| grows 2.7×, and there's +5.3 dB when it comes back.

**Synthetic cases** (current mode; talk = G-C1 overlaid):

| case | no talk | with talk |
|---|---|---|
| step: −20 dB for 15 s, full band | no excess | 15.5 s, 7.1 dB, \|W\| 2.3× |
| step-hp: −20 dB, high-passed > 1 kHz (low bins starved) | 5 s, 7.6 dB | **16.5 s, 33.1 dB, \|W\| 15.5×** |
| nearsilent: 3 s at −60 dBFS | no excess (\|W\| 1.3×) | **25.1 dB, \|W\| 15.5×** |
| gap: 2 s exact silence | none | 0.5 s, 1.3 dB |
| slip 15 / 30 ms | ≤ 1.3 dB | ≤ 2.3 dB, ≤ 4 s |
| slip 200 ms | 5.4 dB, 6 s | 5.8 dB, 8 s |

`sumnorm` was no better in any case and often worse.

**The mechanism.** In the nearsilent + talk case, per 0.5 s:
- the reference's smoothed power `_pxx` fell **~37 dB** (+6 → −31 dB);
- the coherence gate did close, but only by ~13–17 dB (rate 0.4–0.6 →
  0.02–0.06);
- `reg = REG_FRACTION × mean(_pxx)` fell with the reference, so there's no
  floor.

Net: the normalised step on a talk-dominated error ran at ~100× its normal
size, and |W| grew 2.9 → 43.6 in 2.5 s. Then +25 dB when the music
returned. Without talk the error is only the noise floor, so nothing grows.
Exact silence is safe, because the pass-through branch skips adaptation.
**Quiet but non-zero is the hazard**: a soft track opening, a fade, a quiet
passage, or quiet material that leaves bins empty.

**What it rules out or qualifies.**
- **The plan's leading hypothesis is ruled out.** Its `overstep` measure
  (summed partition power / the normaliser) stayed ~1–1.8 throughout, and
  normalising by the summed power doesn't help.
- **Reference slips are secondary.** 15–30 ms costs ≤ 2.3 dB for ≤ 4 s,
  and 200 ms ~5.5 dB for 6–8 s. The 23:01:18 live case had no slip (FIELD-NOTES
  2026-12-10).
- **Pausing adaptation for long is itself harmful under talk.** Frozen for
  20 s, the filter was fine for ~5 s, then fell behind as the music got
  louder and excited bins it hadn't learned: ~10.8 dB in several talk cases,
  14.2 dB at the clip's *Dangerous* control. A fix must not freeze broadly.
- **The divergence guard** caught the large blow-ups within 0.5–1 s, but
  not the milder ones (quiet passage: streak peaked at 24 of 32, never
  fired).

**Indicated for step 2** (for the founder's decision; the plan amendment
records it): **bound the step when the reference goes quiet**, by flooring
the normaliser at a fraction of the **long-term** reference power (seconds,
not 150 ms). When the music is steady, the long-term and short-term powers
agree, so steady-state behaviour shouldn't move. When the reference
collapses, the step stays at normal size or below, instead of 100×. The
fraction is a new constant, so it's swept on the plan's regression set,
not picked. The F2 guard change is then judged on what remains (the
milder cases). F3 stays in reserve.

## 2026-12-10 (night, live, founder + 3 guests) — M12-09 group session: under group talk the live canceller matches offline `cancel()` window for window; 11-21 is not reproduced (R4), with reference slips (R3)

**What this was.** The run sheet `docs/LIVE-SESSION-M12-09-GROUP.md`,
on `main` @ `ae7843a`. Preflight B (Claude, before the guests started): clean tree, matching
`origin/main`; 454 tests pass; `m12_09_clip_compare.py --help` lists
`--phase`; `audio.py` has `DIAG_REF_DELAY_S`; nothing on :8000 and no
dashboard or recorder process; `.env` has no
`RTR_PLAYBACK_REFERENCE_*` / `_CANCEL_*` / `RTR_DEBUG_*` lines and no
rescue flag; `record_frames.py --help` runs; 746 GB free. **The founder
started and stopped the dashboard and the frame recorder**, each in its
own PowerShell window, with reference on, cancellation on and
`RTR_DEBUG_CANCEL_CLIP_S=660`. Claude confirmed that the process on :8000
was the one just started (created 22:42:49; FIELD-NOTES 2026-09-06) and
that the log showed `playback reference from 'Speakers (Cirrus Logic XU
(with APO Extensions))'` and `analysing 'Microphone Array on SoundWire D
(playback cancelled)'`. Claude started nothing.

**Launch deviation: Device Guard.** The first launch, as written in run
sheet E, failed: Windows blocked `.venv\Scripts\read-the-room-dashboard.exe`
("blocked by your organization's Device Guard policy"). That file is pip's
generated launcher (dated 2026-09-05); `.venv\Scripts\python.exe` was not
blocked. The founder launched the same entry point
(`dashboard.__main__:main`) as `.venv\Scripts\python.exe -m dashboard`, with
the same redirect. Same code, same venv. Why the launcher is now blocked
(Smart App Control or a policy update) is not investigated; until it is,
run sheets that use the `.exe` launchers need the `python -m` form.

**Files (kept under `data/`, not committed; CLAUDE.md recording policy):**
- log `data/sessions/live-2026-12-10-m12-09-group.log`;
- frames `data/sessions/live-2026-12-10-m12-09-group.frames.jsonl` (625
  state frames, 22:43:12–23:04:00);
- clip `data/captures/live-clip-20261210-224624.{mic,clean,ref}.wav` +
  `.json` (660 s from 22:46:24.5; `resyncs_during` 0, `ref_read_delay_s`
  1.008, `ref_zero_fraction` 0.0073).

**Conditions** (run sheet C, filled in from the founder's report).

| setting | value |
|---|---|
| Room / spot | the living-room alcove, laptop on the TV stand in the usual spot |
| People | **4: JS (founder), GS, AT, JG**, the same four throughout |
| Recording notice | the founder read section D to the guests at **22:40:00**, before the dashboard started; all agreed |
| Seating | ~1.5 m from the laptop (founder's estimate) |
| Windows volume | 32 %; 66 % from 23:00:25 (G4) |
| Mic input | 34 % (checked) |
| Power | **on battery, not plugged in** (deviation) |
| Other apps | **a few left open** (deviation; which ones not recorded) |
| Dolby Atmos, Spotify 100 % / Normalize / flat EQ, Do Not Disturb | reported as set |

Both deviations add load or power management, the suspects from 11-21.
They make this session's conditions, if anything, harsher than planned.

**Timeline** (founder's times; log, override and frame times).
- 22:43:12, first frame: Spotify was **already playing** *Shook Ones,
  Pt. II* on an **Amazon device**, not the laptop (reference "silent").
  At 22:44:06 playback moved to the laptop (frames' `device_id`); the
  reference reads −15 dBFS from 22:44:10. RTR made no Spotify play call
  before the founder's pick (the log's first `PUT /me/player/play` is
  22:48:38), so RTR's bootstrap did not start the music. **The founder
  moved playback from the Amazon device to the laptop.**
- 22:45:03, RTR pushed *Dangerous* inside the boundary window; at the
  22:45:18 boundary *ZEZE* played instead. 22:47:34–22:47:44, two tracks
  lasted 6 s and 4 s (*L'Arlésienne* Prelude, *Clair de Lune*) before
  *Money Longer*: **the founder skipped them by hand, before the pick**
  (the run sheet forbids touching Spotify only after it). 22:47:33, "pushed track 'Dangerous' never observed after 2
  boundaries … next-up slot cleared". *Dangerous* then played at
  22:54:20, after the founder's pick: it was still in Spotify's
  append-only queue.
- 22:46:00, the live canceller's first lock; 22:46:24, "diagnostic clip:
  recording 660 s"; 22:57:25, "diagnostic clip written".
- **G1 22:48:37**: the founder's **Hip-Hop / mid** pick (override
  `action: manual`; `PUT play` 22:48:38) → *Champagne Poetry* (Drake),
  which earned `played_through` at 22:54:19. The founder counts this
  click as the start of the test. The frame recorder had been running
  for at least a minute by then (founder).
- **G2 22:53:27**: everyone silent. One guest made soft GameCube
  controller sounds until ~22:53:34 (7 s); the clip's first settled G2
  window starts at 22:53:39, so they fall inside the excluded transition.
- **G3 22:56:27**: talking again.
- **G4 23:00:25**: Windows 66 %.
- 23:04:05: the founder stopped the frame recorder, then the dashboard.

**The clip window shifted.** The sheet expected the clip to start ~30 s
after a lock that follows the pick. The music was already playing, so the
canceller locked at 22:46:00 and the clip ran 22:46:24–22:57:25: ~2 min
of talk before the pick, **all of G1 and G2**, and only the first ~50 s
of G3. The pre-registered talk windows (G1 + G3 settled windows in the
clip) still number 65, well over the 10 required.

**Clip comparison** (`python scripts/m12_09_clip_compare.py
data/captures/live-clip-20261210-224624 --phase pre=22:46:24 --phase
G1=22:48:37 --phase G2=22:53:27 --phase G3=22:56:27`; no zero-fill
warning). Per phase, settled windows, transitions excluded:

| phase | n | live energy | offline energy | live music | offline music | clean louder |
|---|---|---|---|---|---|---|
| pre (talk) | 22 | 2.4 dB | 2.4 dB | 18.0 dB | 18.1 dB | 14 % |
| G1 (talk) | 56 | 2.7 dB | 2.7 dB | 17.5 dB | 17.5 dB | 4 % |
| G2 (silent) | 34 | 8.7 dB | 8.9 dB | 22.7 dB | 22.8 dB | 0 % |
| G3 (talk) | 9 | 5.2 dB | 5.2 dB | 20.8 dB | 20.8 dB | 0 % |

Over the 65 talk windows pooled: live music reduction **18.2 dB**, offline
**18.2 dB**; offline − live median **0.0 dB**, largest single window
**0.3 dB**; energy reduction 2.9 / 2.9 dB; live clean louder than the mic
in **2 of 65** (3 %). The offline canceller reproduced the live relock
sequence (offline re-locks at 14, 88, 456, 600 s ↔ live 22:46:00, 22:48:00,
22:54:00, 22:56:30).

**Section G, line by line.**
- **R1, live path at fault: does not hold.** Offline exceeds live by
  0.0 dB (median over the talk windows), not by more than 1.2 dB.
- **R2, this group's talk defeats any canceller: does not hold.** Live is
  within 1.2 dB of offline, but offline music reduction is 18.2 dB, not
  below 12.4 dB.
- **R4, not reproduced: HOLDS.** Live within 1.2 dB of offline and offline
  ≥ 12.4 dB. Under four people's conversation at ~1.5 m and 32 %, the live
  canceller removed the music as well as offline `cancel()` does on the
  same audio, and by more than offline did on 11-20's lowest group take
  (13.6 dB; songs differ, so that last comparison is indicative only).
- **R3, reference slips: HOLDS.** Inside the clip the live canceller
  re-locked 3 times (shift 22:48:00, reset 22:54:00, shift 22:56:30), the
  offline lag changed at 88, 456 and 600 s, and live reports carry
  `lost=+N ms` with N > 0 (+4, +5, +11 ms). Data discontinuities: **6 in
  the clip, 35 in the session** (~21 min). Note: most `lost=` values
  alternate +11 / −11 ms between reports and net to ~0, which looks like
  accounting jitter rather than lost audio; the rule as written counts any
  N > 0, so R3 holds as written.
- **R5, the canceller adds energy: does not hold.** 3 % of talk windows
  (G1 4 %, G3 0 %), at or below 10 %. G2: 0 %.

**Reported, not decided on.**
- **Frames, per phase** (`loudness_dbfs` − `clean_loudness_dbfs`, frames
  with music; the 11-21 measures):

  | phase | frames | raw − clean, median (p10 / p90) | clean louder | dominance, median |
  |---|---|---|---|---|
  | pre | 160 | 0.0 dB (−0.2 / 3.5) | 14 % | 0.05 |
  | G1 | 145 | **2.7 dB** (1.4 / 4.4) | **3 %** | 0.62 |
  | G2 | 90 | 7.6 dB (2.6 / 12.1) | 0 % | 0.99 |
  | G3 | 119 | 3.6 dB (0.9 / 5.8) | 5 % | 0.64 |
  | G4 (66 %) | 108 | 6.3 dB (3.3 / 8.4) | 4 % | 0.92 |

  11-21's were 0.1–0.5 dB with 31 % clean louder. G1 here sits with the
  offline 11-20 group takes (2.3–3.5 dB, 0–7 %). (The `pre` row includes
  the Amazon-device minute, when the laptop played nothing.)
- **Slips cost seconds, not the session.** The discontinuity before
  22:54:00 was followed by a reset re-lock (0.5 dB in that report) and the
  one at ~22:56:15 by a ~10 s drop during the silence (clip windows
  585–595 s: 2.6 / 3.5 dB energy, music 3.8 / 5.6 dB, against ~12 / ~25 dB
  around them) and a shift re-lock at 22:56:30. Each recovered within
  ~10–20 s.
- **Clean louder at song changes, live and offline alike.** The two
  pre-pick windows at clip 70–80 s (22:47:34–44, the two skips; reference
  −29.5 then −8.2 dBFS) read −12.1 / −10.9 dB live and −14.5 / −15.9 dB
  offline (live report 22:47:40: coherence 0.009, −14.6 dB). The two
  clean-louder talk windows in G1 (clip 260–265 and 275–280 s) fall in a
  quiet passage (reference −25 to −17 dBFS) and read −2.0 dB both ways.
  Since offline does it too, this is the canceller's behaviour on abrupt
  reference changes and quiet passages, not the live path. 11-21 had
  several manual picks; whether its 31 % clean-louder frames cluster at
  track changes is the R4 next step below.
- **G1 vs G3** (different songs, ±5.5 dB from the music alone): music
  reduction 17.5 vs 20.8 dB (G3 only 9 windows).
- **G4:** raw − clean 6.3 dB at 66 % under talk, vs 3.6 dB in G3 at 32 %:
  louder music relative to the same talk, as expected for a talk-capped
  measure.
- **Headcount (M12-07 evidence), 4 people talking, cancellation on:**
  `solo` in **145 / 145** G1 frames, 107 / 119 in G3 (12 `pair`), 108 /
  108 in G4 (confidence median 0.65–0.72). Before the pick, 79 `solo`, 51
  `pair`, 20 `3`. Group talk with clean frames is badly undercounted.
- **Queue (M9-07 observation, pre-pick):** the 22:45:03 push of
  *Dangerous* did not play at the next boundary; it played ~9 min later,
  after the manual pick, by which time the controller had cleared it as
  "never observed". The boundary it missed came 72 s after the founder moved
  playback from the Amazon device, and the hand skips followed, so it is
  not a clean M9-07 counter-example;
  recorded, not filed.

**What it means for M12-09.** The 11-21 condition (a group talking at
~1.5 m, 32 %) does not by itself defeat the live canceller, and the live
path does not fall short of offline on the same audio, even on battery
with apps open. Reference slips happen (R3) but cost ~10–20 s each at
this rate. The dropout/misalignment hypothesis is therefore **not
supported as the cause of 11-21's result in this condition**; what
differed on 11-21 (5 people, the `cancel-on-by-default` branch, four
manual picks and their track changes, load) is unexplained. **Next (R4):**
check 11-21's differences against this session's frames, starting with
whether 11-21's clean-louder frames cluster at track changes. Then the
founder's decision on the M12-09 fix proposal; `cancel-on-by-default`
stays parked until then.

**Addendum, same night (offline, Claude): the R4 check against 11-21.**
- **11-21's frames were never saved.** They were read from the websocket
  and summarised (FIELD-NOTES 2026-11-21), so the frame-by-frame check
  ("do the clean-louder frames cluster at track changes?") can't be run.
  The surviving 11-21 data are the summary tables, the shell-log counts and
  `data/overrides/2026-11-21.jsonl` (6 records, each with a state
  snapshot).
- **Same canceller code.** `src/sensing/aec.py` is unchanged between the
  11-21 build (`cancel-on-by-default` @ `4a1903b`, which already contains
  M12-08 `dbcd33e`) and tonight's `main`. `audio.py` gained only the
  M12-09 diagnostics (energy sums per block, the report, the clip); the
  engine lost only the branch's fall-back-on-reference-failure. **Code is
  not the difference.**
- **Track changes can't account for 11-21's 31 %.** Tonight, frames
  arrive at 0.50 / s (11-21: 299 frames in 01:30–01:40, the same rate). Of
  tonight's 586 music frames on the laptop, 26 (4.4 %) were clean louder.
  12 of those fall within 20 s after a track change (12 / 57 near a change,
  14 / 529 elsewhere). 11-21's 01:30–01:40 window held at most three track
  changes (*Red Button* → *Who Told You* at 01:32:33, then *On BS*).
  Even if **every** frame within 20 s after each one were clean louder,
  that is ≤ 60 s of 600 s, **≤ 10 %**, against the 31 % observed; at
  tonight's near-change rate, ~2 %. The effect did exist on 11-21: the two
  override snapshots at the 01:29:41 / 01:29:48 change (*Dai Dai* ending,
  then the Hip-Hop pick) read clean **14.4 dB** and **6.9 dB** louder than
  raw. It is ruled out as the main cause.
- **The dropout rate doesn't separate the nights either.** Tonight: 35
  "data discontinuity" warnings after the music reached the laptop
  (22:44:10–23:04:05), **1.8 / min**. 11-21: ~60 in 01:21–01:47,
  **~2.3 / min**, in bursts of up to 6. The rates are similar.
- **What a burst costs, seen in tonight's log.** At 22:58:50–22:59:14 a
  burst of **12** warnings in ~25 s moved the lag −2092 → −3571 → −5139 →
  −5446 samples (**~210 ms** in all) through two resets and a shift.
  Reduction was −0.4 to +0.7 dB for ~30 s, and frames 22:59:04–14 were
  clean louder; it recovered by 22:59:30 (5.2 dB). The other clean-louder
  runs: first lock (22:46:20–22), the pre-pick skips (22:47:40–56), a
  quiet passage (22:50:52–51:06), and the change to *It's Only A Paper
  Moon* (23:01:16–22). Each lasted ≤ ~20 s.
- **The lost-audio estimate misses these slips.** The warnings come from
  the loopback (`soundcard`; the mic is on `sounddevice`). Yet during the
  22:59 burst the live reports read `lost=-85 ms` and `lost=-111 ms`: the
  deficit *fell* by ~200 ms while the lag moved ~210 ms. So `lost=` (from
  `ReferenceSource.deficit_frames`) doesn't measure what a burst does to
  alignment; the **lag change** does. R3's `lost=+N ms` criterion therefore
  under-counts slips. The clip's offline lag timeline, and the live lag
  history, are the measures to trust. Why the deficit moves the wrong way
  (a catch-up delivery after the overflow, or the estimate itself) is not
  established.

**Where this leaves 11-21.** Song changes, the code and the dropout rate
are all ruled out or don't separate the nights. Tonight every slip
recovered within ~10–30 s. 11-21 spent a third of its frames clean louder,
so something there kept the canceller misaligned or slow to recover for
minutes. The surviving data can't say what: 11-21 logged no canceller
state. Remaining differences: 5 people vs 4; two launches, with ~35
warnings in the first launch's ~3 min while the models loaded; burst
structure (unknown beyond "up to 6"). The nearest observed instance is
2026-11-23's ~90 s of negative reduction after first lock, with the filter
carried through three "shift" re-locks. **11-21 is not attributable from
what survives.** The open question for M12-09 becomes **recovery**: does a
slip ever fail to recover within ~30 s? Every future live run with
cancellation on now logs the canceller state every 10 s, so the next long
session can answer it from the log alone, without a clip.

## 2026-11-23 (late afternoon, live, founder alone) — M9-07 focused re-check: every pushed track played next; the next-up line hid a pushed track behind a newer pick (fixed)

**What this was.** The re-check in `docs/LIVE-SESSION-M9-07-RECHECK.md`,
run on `m9-07-queue-slot` (`de02fc4`). Claude ran the preflight: clean
tree, 443 tests passing, nothing on :8000, and no
REFERENCE/CANCEL/DEBUG lines in `.env`. The founder used a fresh window
and cleared the earlier session's `$env:` variables. **The founder
started and stopped the dashboard.** The process on :8000 was created at
15:34:01, which matches the log
(`data/sessions/live-2026-11-23-m9-07.log`). Source: raw mic, with no
cancellation (`capturing from 'Microphone Array on SoundWire D'`).
Conditions:
- the founder alone, reading aloud from printed or phone text, close
  enough to read the dashboard (distance not reported);
- Windows 32 %;
- Spotify untouched after the start.

At launch Spotify reported no active player (`204 No Content`).
RTR's bootstrap still started the first song: *Roses*, 15:36:27, cell
`('solo','low','low')`.

**Result, against the pre-registered reading.** There were 26 selections
and 6 pushes, one per song change. The founder observed 5 of the
changes:

| # | pushed | crossed (log / `played_through`) | founder's line in the last ~20 s | played next |
|---|---|---|---|---|
| 0 | *Dumky* (Dvořák) 15:37:50 | 15:38:04 | (the founder noted it as the first song) | ✓ |
| 1 | *French Quarter* 15:42:10 | 15:42:29 | held, then `(queued in Spotify)`; seen in Spotify's queue too | ✓ |
| 2 | *Red Button* 15:46:18 | 15:46:32 | held 15:45, `(queued in Spotify)` 15:46 | ✓ |
| 3 | *SOMEBODY LOVES ME PT. 2* 15:48:59 | 15:49:14, **substituted ID**, `matched by title+duration` | held 15:48, `(queued in Spotify)` 15:49 | ✓ |
| 4 | *Gas Drawls* 15:51:59.4 | 15:52:16 | *Gas Drawls* held at 15:51. **Never saw `(queued in Spotify)`**: the line showed a different song, held | ✓ |
| 5 | *?* (MF DOOM, Kurious) 15:55:59 | 15:56:15 | `(queued in Spotify)` | ✓ |

- **Controller: pass.** Every pushed track played next, and each earned
  `played_through` (6 records in `data/overrides/2026-11-23.jsonl`).
  There was a push at every song change while the founder talked: no
  stall, the original M9-07 failure. The substituted-ID path fired once
  more (#3). There was no "never observed" warning, and at least 3
  changes were observed.
- **Display: a defect, found here and fixed.** In #4 a new selection
  (*Housekeeping Knows*) arrived **0.6 s after the push**
  (15:52:00.1). `PlaybackController.snapshot()` returned
  `_intent or _queued`, which prefers the newer held pick. So for the
  song's last ~16 s the line read *Housekeeping Knows (held)*, although
  *Gas Drawls*, already in Spotify's append-only queue, played next.
  #1 had the same masking 4 s after its push (*I Was Doing All Right*,
  15:42:13). The founder saw `(queued)` before then.
  **This also explains the earlier session's *It's Up***
  (FIELD-NOTES 2026-11-23, afternoon). It was selected 1 s after
  *TWIST & TURN*'s push (14:41:13 → 14:41:14), so the line read "next:
  It's Up" while *TWIST & TURN* played.
- **Fix (`ce96c33` on `m9-07-queue-slot`):**
  - `queued_track` / `queued_state` now carry the **pushed** track
    whenever one sits in the provider's queue;
  - a new additive frame field `held_track` carries the current held
    pick;
  - the line reads `next: <pushed> (queued in Spotify) · then: <held>
    (held)`;
  - a new test (the Gas Drawls sequence) fails on the old code and
    passes. 444 tests pass.

  `queued_track` also appears in the `state` of override and
  `played_through` records. From `ce96c33` on, it names the track that
  plays next, not the newest pick. No analysis reads it. Records before
  the fix keep the old meaning. **Not re-verified live.** The controller's
  pushing is unchanged; only the snapshot's ordering changed.

**Side observation (no new item).** With the founder alone and the raw
mic over RTR's playback, the selection cells were `solo` 15, `pair` 6 and
`3` 5. That is the pre-M12 phantom count over RTR's own playback,
expected with cancellation off (M12 charter; M12-07).

## 2026-11-23 (afternoon, live, founder alone) — M12-09 diagnostics + M9-07 next-up check: live, the canceller removed 6.5–7.6 dB while the founder read; the diagnostic clip's reference is unusable; M9-07 is 2 of 3 confirmed

**What this was.** The session in `docs/LIVE-SESSION-M12-09-M9-07.md`, run
on the test branch `live-session-m12-09-m9-07` (`814e1e8`, which is `main`
`77646fa` + `m12-09-diagnostics` + `m9-07-queue-slot`). Claude ran the
preflight: clean tree, 447 tests passing, nothing on :8000, and no
REFERENCE/CANCEL/DEBUG lines in `.env`. **The founder started and stopped
everything.** It ran in their own PowerShell window with
`RTR_PLAYBACK_REFERENCE_ENABLED=1`, `RTR_PLAYBACK_CANCEL_ENABLED=1` and
`RTR_DEBUG_CANCEL_CLIP_S=60`, logging to
`data/sessions/live-2026-11-23.log`. Claude confirmed that the process on
:8000 was the one just started: python, created 14:28:45, which matches
the log's first line at 14:28:46 (FIELD-NOTES 2026-09-06). The playback
reference was 'Speakers (Cirrus Logic XU (with APO Extensions))', and RTR
analysed 'Microphone Array on SoundWire D (playback cancelled)'. The
2026-11-21 `--- Logging error ---` did **not** recur. The log holds 8
soundcard "data discontinuity in recording" warnings. They carry no
timestamp, so they can't be matched to phases. 2026-11-21 had ~35 and ~60.

**Conditions.**
- **Room:** the living-room alcove, laptop on the TV stand in the gate
  (b) / 2026-11-21 spot, TV off.
- **People:** the **founder alone** at **~1.5 m** (estimated, not taped).
  1.5 m was chosen to match 2026-11-21 and the 2026-11-20 Block G takes
  that M12-09 compares against.
- **Volumes:** Windows 32 % in A and B, 66 % in C. Mic input 34 % and
  Dolby Atmos per the run sheet. The founder confirmed the setup but did
  not separately report the mic-input reading.
- **Reading:** from the laptop screen. The founder could barely read it at
  1.5 m, so the reading was not as even as at 0.6 m. Their attention was
  on the volume changes and on keeping the reading going, not on the
  dashboard (this matters for M9-07 below).

**Phases** (founder's times):

| phase | start | music | founder |
|---|---|---|---|
| — | 14:28:45 | none (Spotify paused on a Ravel track) | — |
| A | 14:34 (genre pick Hip-Hop / mid at 14:34:01, `action: manual`) | *Circo Loco* (Drake, 21 Savage), then the playlist continued, 32 % | silent |
| B | 14:39 | 32 % | reading aloud |
| C | 14:44 | 66 % | reading aloud |
| D | 14:49:10 | paused in Spotify, but see finding 4 | reading aloud until ~14:52 |

The founder stopped the dashboard after ~14:57.

**Canceller, per phase** (from the 10 s `canceller:` log lines).
"Reduction" is 10·log10(Σmic² / Σclean²) over each 10 s report. **This
isn't the metric 2026-11-21 used:** that was each frame's
`loudness_dbfs` − `clean_loudness_dbfs`, and today's dashboard frames
weren't recorded. So today's numbers aren't directly comparable with the
11-21 0.1–0.5 dB.

| phase | reports | reduction median | range | negative | re-locks | lags | lost reference audio |
|---|---|---|---|---|---|---|---|
| A (32 %, silent) | 30 | **1.0 dB** | −7.8 … +19.0 | 11 | 5 | 1354 → 1514 → 1674 → 1834 | ≈ 0 (net −35 ms) |
| A after 14:36:09 | 18 | 5.8 dB | −5.8 … +19.0 | 2 | 0 | 1834 | — |
| B (32 %, reading) | 30 | **6.5 dB** | +2.9 … +8.9 | 0 | 0 | 1834 | 0 ms |
| C (66 %, reading) | 31 | **7.6 dB** | −2.7 … +11.0 | 1 | 1 | 1962 | 20 ms |
| D (paused) | 18 | passes through: 0.0 dB, coherence 0, while silent | — | 0 | 2 (at RTR's restarts) | 1962 → 2534 → 3144 | 80 ms |

**Findings.**

1. **Founder alone at ~1.5 m, the live canceller removes the music.** In
   B and C it took 6.5 and 7.6 dB (median) out of mic energy that
   included the founder's speech, with a steady lag and no negative
   reports in B. **Reference dropouts, M12-09's leading hypothesis, are
   ruled out as the cause in this condition:** lost reference audio was
   0–20 ms per phase, and the lag held. The 11-21 failure therefore
   didn't reproduce with one quiet talker. The conditions that differ:
   - 5 people talking most of the time (double talk and level);
   - a heavier model load (5 voices);
   - ~10× more data-discontinuity warnings on 11-21.

   This points toward double talk or level, but the metrics differ (see
   above), so it is a lead, not an attribution.
2. **After the first lock, ~90 s of negative reduction at a steady lag.**
   The canceller first locked at 14:34:09, then re-locked by "shift"
   three times in 30 s (lag 1354 → 1834) and stayed at 1834 from 14:34:39.
   From 14:34:29 to 14:35:59, 9 of 10 reports were **negative** (down to
   −7.8 dB): the clean stream was louder than the mic. Coherence was
   0.89–0.95 throughout, and `rollbacks` climbed 5 → 20 during the clip
   window (divergence guard). It converged by ~14:36:30. In music-only
   conditions, a filter carried through three shifts adds energy for
   about a minute and a half. That alone could produce 11-21's "clean
   louder than raw" frames after every re-lock.
3. **The diagnostic clip's reference is unusable: a bug in the M12-09
   diagnostics.** `data/captures/live-clip-20261123-143433` covers
   14:34:33–14:35:33, exactly finding 2's window. Its `ref.wav` is
   **97.4 % exact zeros**: about 900 real samples every 32,000 (2 s), 35
   runs. Offline `aec.cancel()` on it **never locked**, and full-clip
   GCC-PHAT peaks at 0.031, with coherence 0.019 at lag 1834. The cause
   is in `CleanSource._observe_block`
   (`m12-09-diagnostics`, `src/sensing/audio.py`). It reads the reference
   at the mic's *current* position (`_ref_get(self._pm - self._pm0, …)`,
   lag 0). The loopback hasn't delivered those samples yet, so
   `read_range` zero-fills them. The 2 s rhythm suggests the pump falls
   briefly behind on each `DelayTracker` estimate (`TRACK_EVERY_S = 2.0`),
   and only then is the reference present. The live canceller reads
   `lag − PRE_DELAY` = 1322 samples (83 ms) further back, so **its own
   input wasn't affected.** But the `reference: … dBFS` figure in every
   log line comes from the same lag-0 read, so **those reference levels
   are unreliable** (lost-audio and deficit come from `ReferenceSource`'s
   counters and are fine). `capture_room_wav.py` doesn't have this
   problem because it reads after the fact. The clip's mic and clean
   tracks were sound (−32.4 and −27.9 dBFS RMS: clean louder, as
   finding 2 says). With no usable reference, **the live-versus-offline
   comparison (M12-09 plan, step 5) couldn't be made.** The clip was
   deleted after this entry, as `docs/M12-09-PLAN.md` D2 promises.
4. **A human pause in Spotify doesn't hold.** In phase D the founder
   paused at 14:49:10. RTR then started a new selection three times
   (`-> play`):
   - 14:49:18, *I Hear Voices Pt. 1*. The founder paused it within ~3 s,
     so the start check logged "nothing started within 3.0 s" and
     briefly dropped to shadow mode;
   - 14:50:21, *Blue Skies*;
   - 14:51:22, *Gameboy in Traffic*.

   The founder paused each one. This is the controller's documented
   bootstrap rule: with nothing audible, the selection starts. Each new
   non-guard emission from the founder's reading triggered a start, about
   once a minute; nothing restarted once the founder fell silent. The
   design has no notion of "a person paused this". Filed as ROADMAP
   M9-08. It also cut phase D into three silent stretches
   (14:49:39–14:50:19, 14:50:39–14:51:19 and 14:51:49–14:52:09). In each,
   the canceller passed audio through unchanged (0.0 dB) and lost audio
   kept being counted. So the control still holds, in pieces. Each
   restart moved the lag (1962 → 2534 → 3144), which is consistent with
   the reference stream restarting.
5. **Phantom `pair` over vocal hip-hop with cancellation on (M12-07, a
   new instance).** The founder saw `pair` while alone and felt the
   dashboard was counting the rappers. **Evidence:**
   - 7 of the 10 logged selection cells were `pair`. Of the 3 `solo`
     cells, two came in phase D with no music, and the third (14:45:16)
     came in phase C;
   - the 14:49:18 selection, 8 s after the pause and with music still in
     the buffer, was `pair`;
   - the `played_through` record at 14:45:47 carries `headcount_bucket:
     "pair"` (confidence 0.16) and `headcount_recent_raw_log2` [1.585 ×4,
     0.0], which is raw bucket-3 updates, during *TWIST & TURN*.

   This matches M12-07 (vocal hip-hop the worst case) and adds a
   live-dashboard data point at ~1.5 m. No new item.

**M9-07 — next-up** (the founder's notes against the log):

| founder's note | log | verdict |
|---|---|---|
| next: *TWIST & TURN* → it played | selected 14:40:10; `pushed next-up … inside the boundary window` 14:41:13; `crossed the boundary as spotify:track:3K9SEwkE7WJQjCXU5uTdj9 (matched by title+duration)` 14:41:24; `played_through` at 14:45:47 with the selection's attribution | **confirmed:** the substituted-ID case M9-07 fixes, and the substituted play earned `played_through` |
| next: *Healing* → it played | selected 14:45:16; pushed 14:45:32. It was the `queued_track` (`queued_state: pushed`) in the 14:45:47 record. A same-ID crossing isn't logged, and no "never observed" warning followed | **confirmed** |
| next: *It's Up* → it played | selected 14:41:14 as **held** and replaced at 14:42:22 by *Stompin' At The Savoy*. **Never pushed.** The songs after *TWIST & TURN* (*Healing*) and after *Healing* (paused mid-track) weren't it | **not consistent with the log** |

The founder doesn't remember when *It's Up* played, or whether the line
said `(held)` or `(queued in Spotify)`. They remember only "next: It's Up".
The likeliest reading is that they saw the held selection during *TWIST &
TURN* (14:41:14–14:42:22). It's unresolved: the token lacks the
recently-played scope, and the session recorded no frames. **The founder
wants a focused re-check with attention on the next-up line**, so the
merge decision waits for it.

**M12-09 status.** The diagnostics ran and the live log lines work. Lost
audio, lag, re-locks and reduction are all usable; the reference level is
not (finding 3). The acceptance criterion, attributing the
ineffectiveness, is **not yet met**:
- dropouts are ruled out for the founder-alone condition;
- 11-21's condition isn't reproduced, and the comparison clip failed.

The next step is the clip fix (read the reference far enough behind the
loopback's head), then a session with the 11-21 condition (several people
talking) and a working clip. `cancel-on-by-default` stays parked.

## 2026-11-21 (night, live, founder + 4 people) — cancellation-default live check (D3): the plumbing passes, but live, the canceller doesn't remove the music

**What this was.** The live check that `docs/M12-CANCEL-DEFAULT-PLAN.md`
(on branch `cancel-on-by-default`, pushed; not merged)
(D3) requires before `cancel-on-by-default` (`4a1903b`) can merge. The
founder ran the dashboard in its own PowerShell window from that branch,
with `.env` unchanged, so the new defaults applied: reference on,
cancellation on. Claude confirmed that the process on :8000 was the one
just started (created 01:20:57, from the repo's venv; FIELD-NOTES
2026-09-06). Claude then read the dashboard's websocket frames,
read-only. **Claude started nothing.** No audio was written to disk: the
dashboard holds the reference in memory and writes no captures. The
founder first launched at 01:17:33, then relaunched at 01:20:59. The
session ran on past this write-up (the founder kept it going for the
night). The frame numbers cover **01:21–01:40**, and the founder's pasted
shell log covers **01:17:33–01:46:54**.

**Conditions — not the protocol's.** The plan called for the founder
alone. Instead **5 people** were present, all at **~1.5 m** from the
laptop and **talking most of the time**. Windows volume **32 %**,
Spotify at 100 % (as in the 2026-11-20 fixed conditions). **Room: the
living-room alcove, laptop in the same spot as the M12 gate (b) session**
(2.8 m × 3.35 m, on the TV stand; FIELD-NOTES 2026-11-20).

**Song decisions** (from the shell log and `data/overrides/2026-11-21.jsonl`).
RTR didn't start the music, because the founder started it first. While
the models load, a recommendation is a guard, and a guard never starts
playback (controller docstring). So "it didn't autostart" is the
deliberate guard, not a regression: this branch doesn't touch the
playback or mapper start path.
- **The founder's genre picks**, made with the dashboard's genre-pick "play it" control.
  It plays a track from RTR's own mapped playlist for the chosen genre and
  tier, inside that playlist's context (`controller.manual_pick`, recorded
  as an override, `action: "manual"`), so Spotify carries on through that
  playlist afterwards:
  - 01:19:35 (first launch) → *No. 1, Nimble Feet*;
  - 01:22:06 → *Somebody Loves Me*;
  - 01:25:53 (Pop / mid) → *Dai Dai*;
  - 01:29:48 (Hip-Hop / mid), "to start playing songs that matched the
    room" (founder) → *Red Button*. Spotify then continued that playlist
    (*Who Told You*, *On BS*), not RTR's held picks (*All The Things You
    Are*, *Tick, Tock*, *Girls Need Love*, *Doomsday* were held at those
    boundaries).
- **RTR's own picks:**
  - *Morse* (01:22:06, `('pair','low','low')`, bootstrap play), replaced the
    same second by the founder's manual pick;
  - the **Mozart Clarinet Concerto, Rondo** (selected 01:23:40 for
    `('3','mid','low')`, pushed inside the boundary window 01:24:58). This
    is **the only RTR selection that played**;
  - about 30 more next-up selections through 01:46 (mostly `solo` cells:
    jazz, MF DOOM instrumentals, Michael Jackson). **None was pushed**: see
    finding 2.

**Checklist (plan D3).**
1. Start-up log lines, from the founder's pasted shell log, at both
   launches: "playback reference from 'Speakers (Cirrus Logic XU (with APO
   Extensions))'" and "analysing 'Microphone Array on SoundWire D
   (playback cancelled)'". **No "playback cancellation off" line** through
   01:46:54. **Pass.** Each launch also printed `--- Logging error ---`
   right after the torchaudio warning. Its traceback isn't in the paste,
   and it is not yet explained.
2. `analysis_stream` is `clean` on **every frame read (548)**, and the
   `clean_*` fields are populated while music plays. **Pass.**
3. `data/track_signatures-lenovo.clean.json` **was created during the
   first launch**. The second loaded "2 track signature(s) measured on
   … 'capture': 'CleanSource' …" at 01:20:59 (stamped 01:20:44), and the
   file was last written at 01:32. **Pass.**
4. Frames updating, music playing: `playback_status: active`, no
   `playback_error`, and emotion and headcount `ready` from ~01:21. No
   gap was seen in the frames. **Pass** on the frames; the founder's
   window decides "no exceptions".
5. The optional reference-failure test: not run.

**The finding: the live canceller isn't removing RTR's music.** While
music played, raw loudness minus clean loudness (each frame's
`loudness_dbfs` − `clean_loudness_dbfs`) was:

| window | frames with music | raw − clean, median (p10 / p90) | clean louder than raw | reference dominance, median |
|---|---|---|---|---|
| 01:21–01:29 | 227 | **0.1 dB** (— / 3.1) | some frames | 0.58 |
| 01:30–01:40 | 299 | **0.5 dB** (−1.8 / 2.6) | **31 %** | 0.35 |

The same measure, offline, on the 2026-11-20 Block G takes: 4 people at
~1.5 m, 32 %, similar tracks, the same code (`aec.cancel`, per 5 s
window from the canceller's lock + 10 s):

| take | raw − clean, median (p10 / p90) | clean louder | dominance, median |
|---|---|---|---|
| G-MX-H32 | **3.4 dB** (1.7 / 5.3) | 0 % | 0.68 |
| G-MX-I32b | **3.5 dB** (0.5 / 6.0) | 7 % | 0.73 |
| G-MX-J32 | **2.3 dB** (0.3 / 5.0) | 0 % | 0.58 |
| S-MX-H32 (one reader) | 2.2 dB | 0 % | 0.54 |
| S-MO-H32 (music only) | 11.9 dB | 0 % | 0.96 |

Reference dominance is E(echo estimate) / E(mic). Offline, an echo
estimate of 58–73 % of the mic's energy removes 2–3.5 dB. Live, a similar
or smaller estimate removes ~0, and in a third of frames the "clean"
stream is **louder** than raw. That's what an echo estimate that doesn't
match the real echo does: it adds energy instead of removing it. The
frames carry no lock state, so this entry can't say whether the canceller
locked on the wrong lag, diverged under constant five-way double talk, or
was fed a misaligned reference by the live alignment. That alignment is
`CleanSource.align`, which pairs the two rings by their write totals. The
offline captures were recorded in sync by `capture_room_wav.py`. **The
live streaming path has never been checked against real playback in a
room before tonight.** Gate (c) ran `CleanSource` on files.

**Headcount, five people** (all buckets, frames with each track playing):

| track | buckets |
|---|---|
| *Somebody Loves Me* | pair 54, `3` 26, solo 14 |
| No music | solo 15, pair 15 |
| Clarinet Concerto (Rondo) | solo 19 |
| *Dai Dai* (vocal) | **solo 114** |
| *Red Button* (vocal hip-hop) | **solo 82** |
| *Who Told You* (vocal) | **solo 104** |
| *On BS* (vocal hip-hop) | **solo 113** |

Under every vocal track, five talking people read `solo` in every frame.
That's the 2026-09-30 mechanism, which M12 exists to remove. With the canceller
not removing the music, that is what cancellation-on should be expected
to show. It's not evidence about M12-07 (that's measured on locked,
effective cancellation). The accepted undercount trade doesn't cover it
either: this is music swamping the room, not similar voices merging.

**Finding 1 — the reference dropped data constantly. This is now the
leading hypothesis for the ineffective canceller.** The shell log carries
**~35 "data discontinuity in recording" warnings in the first launch's ~3
minutes** (most while the models loaded), and **~60 in the second launch,
01:21–01:47**. They come in bursts of up to 6 (e.g. 01:25:04, 01:36:06,
01:36:37). Compare the 2026-11-20 captures (`capture_room_wav.py`, no
models running): 0–2 per take, except G-MX-I76, taken while other apps
were loading the laptop (88). Each warning is lost loopback audio. The
live reference ring never pads the gap, so each dropout permanently shifts
the reference against the mic, and the canceller must re-lock (~6 s), then
re-converge (~6 s). At ~2 per minute in bursts, it would spend much of its
time misaligned. A misaligned filter is exactly what makes "clean" louder
than raw. **Unconfirmed:** the frames carry no re-lock count. The
dashboard's own model load is the likely driver of the dropouts.

**Finding 2 (playback, not M12) — a substituted track ID jams the
controller's queue slot.** Spotify played RTR's pushed Clarinet Concerto
under a different ID (requested `…3cwGyOXYErgvc4XMRYdM9m`, played as
`…0zhDLBmgNKFejGUkyqMsaQ`). The log already shows the client substituting
IDs on plays ("started … but the provider reports id …", twice). The
controller clears `_queued` only when the playing ID equals the queued ID
(`took_over`). A genre pick doesn't clear it either: `_play_now` clears
`_queued` only if the picked track is the queued one. So the slot stayed
full, and `_observe` never pushed again: **one push all night, against ~30
selections.** The dashboard hides this. Its "next up" (`queued_track`) is
`_intent or _queued`, the held selection, which keeps changing every ~30 s
and so looks like queuing to the operator (founder: "the dashboard seems to
be queuing songs"). The same queued track
then played a **second time**, after *Dai Dai* ended (~01:29:41; the
override record shows it at 0:09 with the Clarinet Concerto still in
`queued_track`). Not caused by this branch: `controller.py` is untouched
since M8. It needs its own ROADMAP item.

**Finding 2 confirmed live (01:47–02:00).** The frames show four song
changes:

| time | started | next-up shown just before |
|---|---|---|
| 01:47:39 | *Wick Man* | *Life Is Good* |
| 01:50:41 | *STAYING ALIVE* | *Gypsy Melodies … Songs My Mother Taught Me* |
| 01:53:39 | *Privileged Rappers* | Beethoven, *Cello Sonata No. 5*, III |
| 01:56:23 | *Wants and Needs* | *Doomsday* |
| 01:59:37 | *What's Next* | *Back in the Days (Skit)* |
| 02:02:35 | *Stories About My Brother* | *Back in the Days (Skit)* |

All six are the Hip-Hop playlist the 01:29:48 genre pick started, in
order. The last two were watched live by Claude's frame monitor. A test was
called in advance: next-up read *Chicago* (Pop, high) at 01:57:05 with
*Wants and Needs* playing. RTR re-picked *Back in the Days (Skit)* before
the boundary, and the founder watched the change.
"It played another Drake song instead of Chicago." The founder had first
read the dashboard as queuing properly. A next-up that changes every ~30 s
over a playlist of similar tracks hides the mismatch, unless one named
title is watched across a boundary.

**Outcome.** The plumbing works: the defaults apply, the clean path runs,
labels and fields are honest about what the engine *thinks* it's
analysing, and nothing fell over. **But the check's purpose fails:**
live, cancellation doesn't remove the music, so turning it on by default
would publish `clean` frames that aren't clean. **`cancel-on-by-default`
is not merged.** Next (proposed, for the founder's approval as a plan):
1. a diagnostic that logs the live canceller's state every few seconds
   (lock, lag, coherence, re-locks, and how much it removes), plus a count
   of reference dropouts and how many samples each one lost, so finding 1
   can be confirmed or ruled out;
2. an opt-in, off-by-default way to save a short live clip of raw + clean
   + reference, to compare with offline `cancel()` on the same audio;
3. then a re-run of this check, first with the founder alone, so a clip
   needs no guests' consent.

The frames from tonight (and the rest of the night) say `analysis_stream:
clean`. Anything they write to the corpus carries that label, so they
can be gated later (invariant 9).

**Filed:** finding 1 and the ineffective live canceller as ROADMAP
**M12-09**; finding 2 as ROADMAP **M9-07**.

## 2026-11-21 (offline) — M12-08: a re-lock across the whole filter now resets instead of crashing

**What changed** (branch `m12-08-relock-shift-guard`, from `main` @
`3e8dd85`, plan approved by the founder 2026-11-20 as in ROADMAP M12-08).
In `src/sensing/aec.py`:
- `_choose_on_relock` returns `"reset"` when the lag change is at least the
  filter length (`P` × `B` = 3,328 taps, 208 ms). Nothing learned survives
  that shift.
- `MdfFilter._shift` zeroes the filter for `|taps|` ≥ its length instead of
  raising.

Every other path is untouched.

**Evidence.**
- **Synthetic:** a +250 ms and a −250 ms alignment step (`tests/test_aec.py`)
  both raised `ValueError` before the fix. Now each re-locks at 18 s with
  a reset, lands on the new lag and re-converges (ERLE > 15 dB in 28–32 s).
  Of the 6 new tests, 4 fail on the old code; the 2 exactly-at-length shifts
  were already safe.
- **The reproduction take:** `m12s-20261120-G-MX-I76-refglitch` (kept with
  the founder's OK) now completes. Re-locks at 18, 26, 118, 126 and 148 s:
  reset, shift, reset, shift, shift.
- **No behavior change elsewhere:**
  - the 2026-11-20 session replay (same command as that entry) gives all 35
    takes and the rule's outcomes **identical** to the recorded JSON;
  - gate (a)'s harness (`m12_partf_replay.py --gate none`) reproduces
    `faithful.jsonl` (830 rows, 15,480 fields, 0 differing);
  - the suite passes: 435 tests, offline.

**What it doesn't fix.** The WASAPI "data discontinuity" dropouts
themselves. They came with load on the laptop (G-MX-I76: 88 warnings; 0
after closing other apps). With the fix, such a dropout costs a re-lock and
a few seconds of re-convergence instead of the night's cancellation.

## 2026-11-20 (evening, live, founder + 3 guests) — M12 gate (b): the M12-05 session, Block S and Block G on one day

**This is gate (b).** The M12-05 protocol was run once on JPad by the
founder, with Block S (founder alone) and Block G (4 people) on the same
day, under one fixed-conditions table. The signed rule (run sheet G) was
then applied by `scripts/m12_session_replay.py`. **Outcomes: M12-03 STAYS
DEFERRED; Rule 1c FILES the phantom-count finding (7 of 9); Rule 2
SWITCHES the mapper to `clean_trend`.** All three are unchanged with either
Block S control dropped. Nothing was tuned in-session. Claude started no
capture: the founder typed every take with `!` in Claude Code's terminal, and
Claude read each take's files after it finished, checking length, continuity,
reference errors and, from S-MX-J32 on, that the reference matched the
intended track.

**Preflight B (Claude, before the first take).** Branch
`milestone-12-hear-the-room` @ `20783a4`, clean, 426 tests pass. `.env`:
the rescue flag is unset (default off), and all nine `RTR_HEADCOUNT_*`
values equal the `config.py` defaults. `--list-devices` names
`Microphone Array on SoundWire D` (the default). The dashboard is not
running. B3: `m12_session_replay.py data/captures/ladder-20261009 --ladder
--no-headcount` gives **48 / 48 energy medians identical** to a fresh
`m12_energy_survey.py` run. (The survey's `X-T1-MO32-atmosoff` diagnostic
is not a replay take, by design.) B4: the founder ran two 10 s
`--reference` test takes (music only, then speaking over music). Both wrote
a `.ref.wav`, and both were deleted.

**Fixed conditions** (filled in at 17:41, before the first take).

| setting | value |
|---|---|
| Room | founder's apartment, living-room alcove, **2.8 m × 3.35 m**, one side open to the rest of the apartment. A new room: 10-26 was the Columbia work room (~5 m × 5 m) |
| Laptop position | on the TV stand, TV behind it (off all session), lid at ~90° |
| Mic input volume | **34 %**. It was **found at 68 %** at the conditions check and set to 34 % before S-C1 (founder confirmed). The B4 test takes ran at 68 %. Cause unknown |
| Mic "Audio enhancements" | off |
| Windows Studio Effects | present (Quick Settings), **not enabled**; camera effects only |
| Lenovo Vantage noise cancelling | no such setting on this laptop |
| Dolby Atmos for Speakers | ON |
| Spotify volume / Normalize / EQ | 100 % / on / flat |
| Repeat-one | on, except S-VS-I (see the take log) |
| Do Not Disturb | on; every no-music reference is digital silence, so no laptop sound got in |
| Power | plugged in |
| Dashboard | not running |
| Solo talk position | **N, 0.6 m, tape-measured, seated**, the same spot for every Block S take |
| Group seating | the 4 people in an arc around the laptop, each **~1.5 m** away |
| Block G occupants | JS (founder), JG, BN, SF, the same four throughout. All three guests agreed to the run sheet D script at **21:04**, before G-C1 |
| First / last capture | S-C1 17:48:59 / G-C2 22:16:56 |

The 10-26 canceller check had left two open questions: Studio Effects and
Vantage noise cancelling. **Neither processes the mic** on this laptop.

**Take log.** Prefix `m12s-20261120`, 36 captures in `data/captures/`
(local, never committed). Every take is 200 s (VS takes 360 s), with
continuity 0.9989–0.9998 and no reference errors. Against 10-26, the
music-only takes sit within ~1 dB at the mic (mic minus reference: H32
−21.1 vs −19.9 dB, I66 −10.1 vs −10.0, J76 −6.5 vs −6.1). The 32 → 66 %
step is 6.7–7.6 dB and 66 → 76 % is 0.7–1.2 dB, the same output ceiling as
10-09 and 10-26. Reading over music adds 0.6–3.4 dB over the same music
alone. The reader's speech is ~4 dB quieter at the mic than on 10-26
(S-C1 −37.0 vs S-C1b −33.0 dBFS); the room and the seat differ, so this is
not attributed.

- **Track I is ~128 s long. The "1.23 s digital silence ~2:08 in" (10-26
  entry) is the repeat-one loop gap**, not a gap inside the track: with
  repeat-one on, every I take restarts I from 0:00 at ~128–129 s. Checked
  by exact waveform match against S-MO-I32's reference (r ≥ 0.993).
- **S-VS-I: GATED (repeat-one off).** At 128 s Spotify advanced to the next
  track for ~6 s (128.6–134.8 s in the reference) before the founder went
  back to I from 0:00. The founder caught it; the reference confirms it.
  The step itself (founder's stopwatch 181 s, audio 180 s) sits in clean
  I. **Re-take S-VS-Ib** (19:38) after S-C2, repeat-one checked: **step at
  181 s** (the founder landed on 66 % at 181 s). For the record, the gated
  take's 2a reading would have been `trend` 0.700 vs `clean_trend` 0.167;
  it is not ruled on.
- **S-VS-Ib's reference has one soundcard "data discontinuity": an 8 ms
  dropout at 111 s** (the reference's offset to track I steps 336 → 328 ms
  there). It falls inside the canceller's characterized 15–30 ms envelope.
  Kept.
- **G-MX-I32: GATED (wrong track).** The founder played the vocal "Rhymes
  Like Dimes", not the instrumental. The founder reported it, and the
  reference matches no take of H, I or J (best r 0.37–0.50 against I, the
  same beat). **Re-taken immediately as G-MX-I32b** (21:26), with the URI
  pasted into search, rather than at the end of the block, so the take
  would exist even if a guest left early. The reference matches I (r 1.00
  at five points).
- **G-MX-I76: GATED (broken reference).** It printed **88** "data
  discontinuity in recording" warnings. Tracked against track I, the
  reference has **18 timing steps** of 11–101 ms, net +407 ms dropped.
  Every other take checked this way has 0–2. The likely cause is load elsewhere on
  the laptop; nothing of Claude's was running during the take. **Re-take
  G-MX-I76b** (21:46), after the founder closed every app but Spotify and
  the terminal: 0 warnings, 0 steps. **The gated take crashes the
  canceller; see finding 4.** Its files were renamed by Claude to
  `m12s-20261120-G-MX-I76-refglitch.*` so the replay skips it. They are
  kept, not deleted, as the reproduction case; the JSON's `wav` fields
  still carry the old name.
- **G-MX-J66: 10 discontinuity warnings, 2 reference timing steps of ~27 ms
  at 7 s and 17 s**, inside the characterized envelope and before or at the
  canceller's lock (30 s). Kept.
- **G-VS-I, first attempt: stopped at the founder's request** (volume not
  at 32 % at the start), stopped by Claude a little over two minutes in. It
  wrote no files, and the re-take reused the name.
- **G-VS-I (22:09): step at 181 s** (founder's stopwatch; the audio's
  mic-minus-reference jumps 5–6 dB at 181 s). **Its reference is 1.9 dB
  louder than every other track-I take** (−13.0 vs −14.8 to −15.1 dBFS),
  evenly across the take, on the same waveform (r = 1.00). That's a pure
  gain before the loopback. Normalize was still on, and I started at 0:00;
  the cause is unknown. Kept: 2a compares the take with itself across the
  step, which a constant offset doesn't move, and the outcome doesn't
  depend on it (below).
- **Moving the Windows volume shifts the reference's timing**, in every VS
  take: S-VS-I −8 ms at 180 s, S-VS-Ib −8 ms at 181 s, 10-26 S-VS-I +40 ms
  at 183 s. Each lands on the second the slider moved, so it also
  timestamps the step. The streaming canceller re-locks through steps of
  this size (M12-02 robustness pass).
- **G-MX-J32 locked late (116 s)**, faint jazz at 32 % under conversation.
  S-MX-J32 locked at 48 s. Every other music take locked within 8–46 s.

**Analysis.** `scripts/m12_session_replay.py data/captures/m12s-20261120
--step-at S-VS-Ib=181 --step-at G-VS-I=181 --gate S-VS-I --gate G-MX-I32
--json data/m12-replay/session-m12s-20261120.json`, finished 23:05. The
config it mirrors is `Config()` defaults as on JPad's `.env` (headcount
interval 2.0 s), per run sheet F. The output is kept locally (`.json` and
`.txt` beside it). The first run (with `--gate G-MX-I76`) crashed on that
take (finding 4). The rerun skips the renamed file, which changes nothing
the rule reads, because a gated take never enters the rule.

The signed rule, cancellation on:

| test | result |
|---|---|
| 1a: music-only eligible > 0.05 | **does not fire.** 0.000 on all 9. Without cancellation, H was 0.915–0.957, and I and J 0.000 |
| 1b: Block G, H solo share over I's and over the controls' (0.433), each by > 0.15 | **does not fire at any volume.** 32 %: H 0.435, I 0.000, but H is only 0.002 over the controls. 66 %: H 0.513 < I 0.637. 76 %: H 0.157 < I 0.553 |
| 1c: locked Block S mix take, solo share more than 0.15 below the controls (1.0) | **fires on 7 of 9.** Not J32 (1.00) and not J76 (0.851, 0.149 under) |
| 2a: `trend` rising after the step minus `clean_trend` rising, ≥ 0.20 | **holds on S-VS-Ib** (0.233 − 0.000 = 0.233). **Does not hold on G-VS-I** (0.767 − 0.700 = 0.067) |
| 2b: clean energy no farther from the controls than published (66/76 %) | **holds on all 12** (6 per block) |
| Outcomes | Rule 1 **STAYS DEFERRED**; 1c **FILE** (phantom count); Rule 2 **SWITCH** (2a holds on one VS take, 2b on all) |

Headcount solo share, cancellation off → on. Block S truth is 1 (the
founder).

| track | 32 % | 66 % | 76 % |
|---|---|---|---|
| H (vocal hip-hop) | 0.70 → 0.84 | 0.09 → **0.28** | 0.05 → 0.42 |
| I (instrumental) | 0.52 → 0.69 | 0.22 → 0.68 | 0.46 → 0.76 |
| J (jazz) | 1.00 → 1.00 | 0.20 → 0.82 | 0.20 → 0.85 |
| controls S-C1 / S-C2 | 1.00 / 1.00 | | |
| volume step S-VS-Ib | 0.56 → 0.97 | | |

Block G, truth 4. All bucket readings (`solo` / `pair` / `3` / `4`) are in
the JSON.

| track | 32 % | 66 % | 76 % |
|---|---|---|---|
| H | 0.79 → 0.44 | 0.09 → 0.51 | 0.09 → 0.16 (`4` read 8 times) |
| I | 0.00 → 0.00 (I32b: mostly `pair`, `4` ×10) | 1.00 (2 hops) → 0.64 | 0.43 → 0.55 (I76b) |
| J | 0.74 → 0.63 | none eligible → 0.61 | none eligible → 0.64 |
| controls G-C1 / G-C2 | 0.245 (`pair` 74) / 0.622 (`solo` 61, `3` 20) | | |
| volume step G-VS-I | 0.30 → 0.83 | | |

Energy minus the controls' mean (66 / 76 %), published with cancellation →
clean:

| | H | I | J |
|---|---|---|---|
| Block S | +0.087 / +0.090 → +0.059 / +0.050 | +0.155 / +0.159 → +0.043 / +0.047 | +0.085 / +0.078 → +0.047 / +0.046 |
| Block G | +0.090 / +0.029 → +0.030 / −0.023 | +0.134 / +0.135 → +0.047 / +0.048 | +0.097 / +0.094 → +0.023 / +0.010 |

Volume steps, rising share before → after the step:

| take | `trend` | `clean_trend` |
|---|---|---|
| S-VS-Ib | 0.000 → 0.233 (step +0.081) | 0.000 → 0.000 (step +0.033) |
| G-VS-I | 0.000 → 0.767 (step +0.183) | 0.000 → 0.700 (step +0.135) |

**Drift check.** Block S energy controls differ by 0.036 (S-C1 0.582,
S-C2 0.618), above the 32 % takes' spread (0.018), so the script flags
`S.energy` as drifting. The reader's voice was ~2 dB louder in S-C2 at the
mic. **Every outcome is unchanged with either control dropped**
(`drift_robust`). Block G doesn't drift (energy gap 0.007; certification
gap 0.000 in both blocks).

**What the outcomes mean.**

1. **M12-03 stays deferred.** Cancellation keeps music-only certification
   at 0.000 on all three tracks at all three volumes. On a second day, in a
   second room, that replicates M12-02 and 10-26 (max 0.011). Vocal music
   doesn't make the group read more `solo` than instrumental does.
2. **Rule 1c files the phantom-count finding, for the third day running**
   (ladder 10-11, 10-26 8 of 9, today 7 of 9). With cancellation on, a lone
   reader reads `solo` in 0.28–0.84 of hops on the firing takes, mostly
   `pair` otherwise (`3` on H76). Today's firing takes span 0.28–0.84,
   overlapping both the ladder's (0.20–0.50) and 10-26's (0.59–0.84). **H at 66 % is again the worst take** (0.28; 10-26: 0.21),
   and jazz at 32 % is clean again. Filed as ROADMAP **M12-07**. The
   residual music after cancellation is the leading hypothesis (the
   10-26 canceller check below: 2–6 dB under the voice at 66/76 %).
   Unmeasured on today's takes.
3. **Rule 2 switches the mapper to `clean_trend`.** The harm-required
   variant needs evidence that the raw trend chases the music, and clean
   energy no worse. S-VS-Ib gives the harm: on a lone reader, the raw trend
   read `rising` for 23 % of the hops after the DJ turned the music up, and
   clean never did. 2b holds on all 12 takes in both blocks: clean energy
   sits 0.01–0.06 from the no-music controls, against 0.03–0.16 for
   published. **The margin is thin**: 0.233 against a 0.20 threshold, on
   one take. G-VS-I doesn't show it, because both trends rose (0.77 / 0.70).
   With four people talking, a room that gets louder when the music goes up
   is what the clean stream should report; the rule doesn't decide that,
   and this entry doesn't either. G-VS-I's 1.9 dB reference offset is on the
   non-holding take, so it can't have produced the SWITCH. Per the test plan,
   SWITCH means a mapper-only diff (read `clean_trend` when present), which
   lands before the merge, under its own review.
4. **New finding: a large reference timing jump crashes the canceller.**
   The first analysis run raised `ValueError: could not broadcast input
   array from shape (2105,) into shape (0,)` in `aec.MdfFilter._shift`,
   called from `_choose_on_relock` on G-MX-I76. `_shift(taps)` assumes
   `|taps|` is less than the filter length (13 partitions × 256 = 3,328
   taps, 208 ms). But a re-lock can move the lag by up to the tracker's
   `MAX_LAG_S` = 0.6 s, and G-MX-I76's dropouts moved it further. Live,
   `CleanSource._run` catches the exception, and the engine falls back to
   raw for the rest of the session (`_fall_back_to_raw`). So it degrades
   honestly, but **cancellation is lost for the night after one bad
   reference glitch**. Filed as ROADMAP **M12-08**. Not fixed:
   REQUIRES-REVIEW.
5. **Block G undercounts four people** (not ruled on): with no music, G-C1
   read mostly `pair` (solo 0.245) and G-C2 mostly `solo` (0.622), with
   `3` and `4` rare. This is the accepted trade ("undercounting beats
   phantom crowds"), here at ~1.5 m on JPad's built-in array. It doesn't
   enter any M12 rule. It's relevant to M9's live-performance hazards and to
   M11's far-field question.

**Recorded here for the first time: the 2026-10-26 canceller check**
(Claude, offline, run after the 10-26 entry was committed). Music-only echo
reduction on the 10-26 takes was **10 dB (H), 12–13 dB (J), 14–15 dB (I)**.
The same code and method on the ladder's MO32 takes give 4.6–7.6 dB, so
the code didn't change; the recording did. On 10-26 the music at the mic was
12–14 dB louder at 32 % than on the ladder (H −31.7 vs −45.9 dBFS), while
speech was only ~6 dB louder. That leaves the residual music at 66/76 % only
**2–6 dB under the voice**. There were 0 divergence resets on all 18 music
takes. The suspected cause of the louder music, the laptop on a desk rather
than mid-room, was not verified. Today's laptop sat on a TV stand, and its
music-only levels match 10-26 within ~1 dB.

**First day-to-day repeatability (Block S, 10-26 → today).** 1a: 0.011 →
0.000 max. 1c: fires 8 → 7 of 9 (H66 the worst both days). 2b: holds 6 → 6.
2a: 0.167 → 0.233. That straddles the 0.20 threshold, so **Rule 2's
outcome on a lone reader is HOLD on one day and SWITCH on the other**:
the margin is within day-to-day variation. Room, seat geometry and the
reader's level all differed between the days.

**What this doesn't show.** Venue loudspeakers or external arrays (M11).
Live music that isn't RTR's playback (M9). Whether `clean_trend` drives
better DJ decisions in a real session: the switch is decided on the
signed proxy, not on outcomes. The WAVs stay on JPad until every decision
above is recorded and any diff it triggered has merged, then they're deleted,
as promised to the guests.

## 2026-10-26 (evening, live, founder alone) — M12-05 Block S as a reference run; NOT gate (b)

**This is not gate (b), and gate (b) stays open.** Block G didn't run: one
of the three guests cancelled during the session, and the rest of the group
then had to leave. The run sheet allows Block G with ≥ 3 people (4 was the
plan), but no group was left. **The founder will retest the full gate (b) on
a future day: a complete Block S and a complete Block G, run on the same
day.** Today's Block S does not count toward it. The same-day rule (M12
test plan) holds: both blocks share one fixed-conditions table, and the
bracketing controls catch drift within a day, not across days. What today
gives is a full Block S as **reference data**. When the gate day reruns
Block S, the two days can be compared, which measures day-to-day
repeatability for the first time. Nothing here was tuned, and nothing
changes because of it.

**Preflight B (Claude, before the first take).** Branch `milestone-12-hear-the-room`
@ `7371112`, clean, 426 tests pass. `.env`: the rescue flag is unset
(default off), and all nine `RTR_HEADCOUNT_*` values equal the `config.py`
defaults. `--list-devices` names `Microphone Array on SoundWire D` (the
default). The dashboard is not running (the only "dashboard" process is
Cirrus Logic's audio utility). B3: `m12_session_replay.py --ladder`
(now with ECAPA headcount) gives **48 / 48 energy medians identical** to a
fresh `m12_energy_survey.py` run, and Rule 1c's solo shares match FIELD-NOTES
2026-10-11 (later) on all 7 locked takes. B4: the founder ran two 10 s
`--reference` test takes (music only, then speaking over music), and both
were deleted. Claude started no capture.

**Fixed conditions.**

| setting | value |
|---|---|
| Room | Columbia work room, about 5 m × 5 m |
| Laptop position | on the desk, about **0.6 m** in front of the founder (estimated, not taped) |
| Talk position | **seated**, the same spot for every take, at about **0.6 m, estimated by eye** (founder's estimate: within ±0.05 m), not tape-measured. The session page said "standing at mark N"; the founder sat throughout. The gate day tapes 0.6 m and sits |
| Mic input volume | 34 % |
| Mic "Audio enhancements" | off |
| Dolby Atmos for Speakers | ON (Dolby mode not recorded) |
| Spotify volume / Normalize / EQ | 100 % / **on** / flat |
| Repeat-one | on |
| Do Not Disturb | on (one notification still got through: S-C1) |
| Power | plugged in |
| Dashboard | not running |
| First capture | 18:31:42; last (S-C2) 20:47:05 |

**Take log.** Prefix `m12s-20261026`, 23 captures in `data/captures/`
(local, never committed). All takes are 200 s (S-VS-I 360 s), continuity
0.999–0.9996, and no reference errors.

- **S-C1, gated.** A notification chime sounded at 180–182 s; the
  reference channel caught it exactly and is digital silence everywhere
  else. The founder started reading ~26 s in, and read ~1.5 m from the
  0.6 m spot (founder's estimate).
- **S-C1b, first attempt: also off the mark** (~1.5 m). Claude renamed its
  three files to `m12s-20261026-S-C1b-far.*` so the replay skips it
  (`skipping unrecognised take 'S-C1b-far'`). It is kept, not deleted. The
  JSON's `wav` fields still carry the old name.
- **S-C1b at ~0.6 m (18:47:23) is the opening control.** Mic speech median
  −33 dBFS, against −37/−38 dBFS for the two off-mark takes.
- **S-MO-H/I/J × 32/66/76 %**, silent. At the mic, music rises **6.0–6.5 dB
  from 32 to 66 %, then 0.8–1.2 dB to 76 %** on all three tracks. The
  reference is flat across volumes (H −11.4, I −14.9, J −18.0 dBFS). This
  repeats the 2026-10-09 finding that JPad's output tops out between 66
  and 76 %.
- **S-MX-H/I/J × 32/66/76 %**, reading. Speech adds +1.3 to +5.0 dB over
  the same music alone. **S-MX-J32's music started 2.4 s after the
  capture** (the reference is silent for 0–2.4 s). The analysis counts
  from the canceller's lock, so that stretch is excluded.
- **Track I has a 1.23 s digital silence about 2:08 into the track.** It
  appears in all four I references (127.5–130.0 s). It's in the recording,
  not a dropout, and the mic goes quiet with it.
- **S-VS-I: the step is at 180 s.** The founder moved the slider at 180 s
  and tapped the page ~10 s late (192 s). The mic, against the reference,
  rises ~4 dB within 180–184 s. The slider briefly overshot to 68 % before
  settling at 66 %. At the output ceiling that's under 1 dB, and it isn't
  visible in the audio. The analysis used `--step-at S-VS-I=180`.
- **S-C2 (20:47:05): Windows muted, Spotify still playing.** The founder
  muted the slider instead of pausing. The reference therefore carries
  track I at −15 dBFS for the whole take: it records before the Windows
  volume. The room heard nothing: the mic's floor between words (p2 / p5
  −52.6 / −50.9 dBFS) equals S-C1b's (−52.0 / −50.5). With I at 32 %, that
  floor sits near −35 dBFS. The canceller never locked on it, and its on and
  off results are identical. It is a valid speech-only control.
  **Lesson for the gate day: pause Spotify for the controls, don't mute
  Windows.**

**Analysis.** `scripts/m12_session_replay.py data/captures/m12s-20261026
--step-at S-VS-I=180 --gate S-C1`, 20:56–21:39 (the lid was briefly
closed; the run continued). The config it mirrors is `Config()` defaults
as on JPad's `.env` (headcount interval 2.0 s), per run sheet F. The output
is kept locally in `data/analysis/m12s-20261026-replay.{json,txt}`. Every
music take **locked within 8–14 s, including all three at 32 %.**

The signed rule, cancellation on (Block S tests only. Rule 1b needs Block G
and reads n/a):

| test | result |
|---|---|
| 1a: music-only eligible > 0.05 | **does not fire.** Max 0.011 (H66, H76). Without cancellation, H was 0.84–0.90 and I/J were 0.000 |
| 1c: locked mix take solo share more than 0.15 below the controls (1.0) | **fires on 8 of 9.** Only S-MX-I32 does not (solo 1.00) |
| 2a: `trend` rising after the step, minus `clean_trend` rising, ≥ 0.20 | **does not hold.** 0.167 − 0.000 |
| 2b: clean energy no farther from the controls than published (66/76 %) | **holds on all 6** |
| Outcomes | Rule 1 STAYS DEFERRED; 1c FILE (phantom count); Rule 2 HOLD |

Headcount solo share, cancellation off → on (truth: 1, the founder):

| track | 32 % | 66 % | 76 % |
|---|---|---|---|
| H (vocal hip-hop) | 0.79 → 0.82 | 0.76 → **0.21** | 0.45 → 0.82 |
| I (instrumental) | 0.46 → 1.00 | 0.04 → 0.84 | 0.05 → 0.79 |
| J (jazz) | 0.63 → 0.74 | 0.62 → 0.77 | none eligible → 0.59 |
| controls S-C1b / S-C2 | 1.00 / 1.00 | | |
| volume step S-VS-I | 0.03 → 0.81 | | |

Energy, published vs clean, minus the controls' mean (66/76 %): H +0.063
/ +0.066 → +0.049 / +0.050; I +0.105 / +0.128 → +0.033 / +0.035; J +0.051
/ +0.062 → +0.036 / +0.036.

**Drift check.** The controls' energy differs by 0.026 (S-C1b 0.637, S-C2
0.663). That's above the 32 % takes' spread (0.012), so the script flags
`S.energy` as drifting. Every outcome is unchanged with either control
dropped. Certification doesn't drift (controls gap 0.000).

**Findings (reference only, not gate (b)).**

1. **Cancellation removes the music's own certification.** The music-only
   rap goes from 84–90 % eligible to ≤ 1.1 %, which replicates M12-02 on a
   new day, in a new room and seat.
2. **Cancellation rescues blinded reading.** The reader's speech went from
   ineligible to eligible: J76 0.000 → 0.989, I76 0.237 → 1.000. This
   matches 2026-10-09 ("blinded reading 19 → 109").
3. **The phantom-count finding reproduces, but milder.** With cancellation
   on, a lone reader is `solo` in 0.59–0.84 of hops on 7 of 8 firing takes,
   against 0.20–0.50 on the 10-09 ladder (stood at a taped 0.6 m mark N). The rest is
   mostly `pair`. **H at 66 % is the outlier** (0.21, mostly `pair`), and
   I at 32 % is the one clean take. Rule 1c's finding is FILED by the
   signed rule. It is the same finding as FIELD-NOTES 2026-10-11 (later);
   today adds a second day of evidence and does not open a new item. The
   milder shares aren't attributed to anything: today's room, seated
   posture and untaped (estimated) 0.6 m all differ from the ladder.
4. **Faint 32 % music locked on every track today.** On the ladder, T1 and
   T2 at 32 % never locked (the B66 envelope). The setup differed (seated,
   0.6 m by eye rather than taped, a different room, laptop on a desk),
   so this is an observation. It
   doesn't revise the envelope.
5. **The volume step barely moves the raw trend** (rising 0.167 after the
   step), so Rule 2 reads HOLD: the mapper keeps `trend`. One reading take
   at one step is thin, and the gate day repeats it with Block G's
   conversation.

**What this doesn't show.** Anything about a group: Rule 1b, the H-vs-I
headcount question, and the 09-30 mechanism with real conversation are
all Block G. Those, and the rule's outcomes, are decided only by the
full gate (b) day. On that day, the founder runs a complete Block S
(seated at a **tape-measured** 0.6 m, Spotify paused for the controls) and a complete Block G
(≥ 3 people), both on one day.

## 2026-10-11 (afternoon, offline) — M12 gate (a): the 2026-09-30 replay reproduces, and "after" equals "before" by decision

**Gate (a)** (ROADMAP § M12): "the 2026-09-30 recording replayed through
the M12-03 gate, with the per-segment table compared against the 'before'
table in FIELD-NOTES 2026-09-30 (night) … The recording has no reference
channel, so this exercises only the reference-free part of M12-03."

**There is no reference-free gate to put in the replay.** Two decisions
and one measurement settled that:
- The D3 survey found the cheap reference-free features detect music, not
  the record's vocals (FIELD-NOTES 2026-10-09).
- M12-03 is deferred (founder, 2026-10-09). Cancellation does its job
  wherever a reference exists, and M12-05's signed rule is what reopens it.
- So the "after" replay is `--gate none`, and its table is the "before"
  table, by decision. The checkable claim is that the harness still
  reproduces 09-30.

**Run.** JPad, branch `milestone-12-hear-the-room` @ `617ccbc`,
14:47–14:51: `scripts/m12_partf_replay.py
data/captures/m7-partf-2026-09-30-16k.wav … --gate none`. The config it
mirrors is the 09-30 session's, as its docstring states.

**Result.** 830 / 830 rows; **15,480 fields compared, 0 differing**
against `data/partf-replay/faithful.jsonl`. The per-segment table:

| segment | buckets | certified ratio | frag |
|---|---|---|---|
| vocal hip-hop (*Tick, Tock*) | solo 117 / pair 23 / `3` 3 | 0.79 | 0.80 |
| instrumental hip-hop (*Rhymes Like Dimes*) | solo 43 / pair 10 | 0.45 | 0.89 |
| big band | pair 40 / solo 2 | 0.46 | 0.81 |
| no music (skip gap) | solo 22 | 0.77 | 0.78 |
| manual Hip-Hop/mid | solo 66 / pair 50 | 0.80 | 0.80 |
| jazz | pair 152 / `3` 108 / `4` 23 / solo 59 | 0.55 | 0.62 |

This is identical to FIELD-NOTES 2026-09-30 (night), "faithful", on every
row.

**Gate (a) is recorded as run.** The 09-30 failure isn't fixed by a
reference-free gate: no recording without a reference can show M12's
fix. What fixes it is cancellation (M12-02), and gate (b) is where that is
measured live, against this table's mechanism. Its instrumental control
is the same *Rhymes Like Dimes* instrumental.

## 2026-10-11 (afternoon, offline) — M12 gate (c): the budget holds with the playback canceller running

**Setup.** JPad, branch `milestone-12-hear-the-room`, `.env` as it stands
(`RTR_TORCH_THREADS=0`), mains power, nothing else running. Gate (c) is
"a `bench_headcount.py --fallback` row on the reference machine with the
M12 path enabled, inside the ~1.66 s headcount budget, with the DSP
heartbeat still never blocking."

`bench_headcount.py` times the workers directly, so until now it never ran
the canceller. **New option `--cancel TAKE`.** Before timing, it replays a
take's mic and reference in real time through the real `CleanSource`, using
the file sources of `bench_cancel_heartbeat.py`. It waits for the
canceller to lock (locked blocks are the costly ones), then times as
before while the canceller keeps running on its own thread. Take:
`ladder-20261009-T3-MX66`, dense rap at 66 %, where the canceller works
hardest. It locked at 8.3 s in every run and stayed locked: 0 resyncs, no
errors. M8 convention: three `--fallback --cancel` runs alternated with
three plain `--fallback` runs, default 20 hops each, 14:37–14:40.

| | headcount mean | headcount p95 | emotion overall mean | emotion overall p95 |
|---|---|---|---|---|
| `--fallback` (plain) | 0.25–0.28 s | 0.25–0.29 s | 0.34–0.41 s | 0.41–0.45 s |
| `--fallback --cancel` | 0.24–0.30 s | 0.28–0.35 s | 0.35–0.44 s | 0.38–0.53 s |
| budget | | **< 1.66 s** | | **< 1.2 s absolute** |

**Heartbeat** (`bench_cancel_heartbeat.py`, the same take, 90 s per mode,
real emotion and headcount workers, 14:40–14:43). Raw: tick interval
p50 / p95 / max 2.000 / 2.031 / 2.031 s, worst tick 31 ms late. Cancelling:
2.000 / 2.016 / 2.032 s, **32 ms late**, every frame `clean`, 0 resyncs.

**Findings.**

1. **Gate (c) passes.** With the canceller running, headcount p95 is at
   most 0.35 s against 1.66 s, and emotion p95 at most 0.53 s against 1.2 s.
2. **The canceller's cost is within run-to-run variance.** Its ranges
   overlap the plain runs'. Its worst run (headcount p95 0.35 s, emotion
   0.53 s) sits about 0.06 / 0.08 s above the plain worst. Run 3 with
   cancellation was faster than run 2 without it.
3. **The heartbeat never blocks with cancellation on.** It's the third
   measurement: p95 2.016 s and 32 ms late here, 2.032 s / 32 ms earlier
   today, 2.032 s / 63 ms at M12-02 step 4. The worst tick in any of them
   is ≤ 3 % of a hop.
4. Today's plain numbers sit a little above the M8 row (headcount p95
   0.25–0.28 s, emotion 0.37–0.40 s on 2026-10-09). That's day-to-day
   variance, and the alternation is what controls for it. Both are far
   inside budget.

**Bounds of this measurement.** One take, the hardest available.
`bench_headcount` times the workers, not the tick (its standing
limitation, README M8 gate). The tick is what the heartbeat bench covers.
If anything compute-bearing changes before the merge (for example the
canceller's lock threshold), gate (c) is re-run.

## 2026-10-11 (offline, later) — M12-05 preflight B3: the session analysis is fixed in code and tested on the ladder

**What was tested.** `scripts/m12_session_replay.py`, the analysis the
M12-05 run sheet (section F) specifies. It must exist before the session
so the pre-registered rule is applied by code written before the data.
Two runs:

1. **`--ladder --no-headcount`** on the 2026-10-09 ladder. All **48 of 48**
   energy medians (raw, published-with-cancellation, clean, across 16 takes)
   are identical to `m12_energy_survey.py`'s (FIELD-NOTES 2026-10-11).
2. **A fake session** (scratchpad, deleted after): ladder takes copied
   under the session's names (`S-*`, `G-*`). Two synthetic volume-step
   takes were made as in the survey's `--step` (a reading control plus
   T1's music-only echo, +8 dB at 90 s). The full replay with ECAPA
   headcount ran end to end. Every rule test (1a, 1b with lock routing,
   2a, 2b), the outcomes, and the drift check evaluate. On ladder audio:
   Rule 1 STAYS DEFERRED, Rule 2 HOLD (both volume steps: `rising` 0.00 in
   `trend` and in `clean_trend`). The fake G block's mismatched
   "controls" (C3 conversation, C2 far) were correctly flagged as drift:
   2b flips when C2 is dropped, and the script prints
   `NOT ROBUST TO DRIFT`.

**A run sheet change the test forced: Rule 2b excludes 32 %.** I had
added locked 32 % takes to 2b. On the ladder, the one locked 32 % take
(T3-MX32) failed it by 0.006: published energy sat 0.000 from the
controls, clean 0.016. At 32 % the music's loudness bias is about zero,
so the gap measures take-to-take talk (the two reading controls alone
differ by 0.011). 2b is back to 66/76 % only, with this as the reason. The
founder's 32 % provision is in Rule 1b instead. There, a firing on an
unlocked H take (the B66 envelope) routes to the canceller's lock
threshold first, then to the classifier.

**Finding (open; no rule covers it): a lone reader over loud music
phantom-counts, even with cancellation on.** Block S of the fake session
is the real ladder audio, so the truth is **1** (the founder reading).
Headcount `solo` share, with cancellation off → on:

| take | 32 % | 66 % | 76 % |
|---|---|---|---|
| T3 (vocal hip-hop) | 0.93 → 0.50 (locked 30 s) | 0.81 → 0.45 | 0.25 → 0.20 |
| T1 (pop) | 0.41 → 0.41 (never locks) | 0.25 → 0.31 | 0.17 → 0.25 |
| T2 (jazz) | 0.87 → 0.87 (never locks) | 0.23 → 0.29 | 0.32 → 0.21 |
| speech-only controls C1/C4 | 1.00 | | |

The rest of each row is mostly `pair`, with some `3` and `4`. So at
66/76 % the residual music, or the voice as heard through it, splits into
a second cluster. Cancellation removes the rap's own certification (T3
music-only eligible 0.535 → 0.000) but not this. It is the opposite of
09-30's failure (undercounting a room of 3 as `solo`), and CLAUDE.md
ranks phantom crowds as the worse error. M12-05's Block S will measure it
again, but its rule has no headcount test for Block S. **Founder
decision:** add a Rule 1c (e.g. Block S `solo` share at 66/76 % against
the controls) before signing, or leave it as a recorded observation.

**Correction (founder, 2026-10-11, after this entry):** the "32 %
provision" in Rule 1b came from a misread instruction, and the founder
withdrew it. Rule 1b is 0.15 at every volume with no special routing.
H's lock state is reported, not ruled on. 32 % stays in the protocol, and
2b's 32 % exclusion (above) stands on its own evidence.

**Founder decisions (2026-10-11, later still):** the M12-05 rule gains
**Rule 1c**. In Block S, a locked mix take whose `solo` share is more than
0.15 below the controls' files a phantom-count finding. Track I is MF DOOM,
*Rhymes Like Dimes (Instrumental)*.

## 2026-10-11 (offline) — M12-04 survey: certification carried most of the music in energy, and M12-02 already cleans it

**Setup.** Offline, on JPad, `scripts/m12_energy_survey.py` over the
2026-10-09 ladder takes. Each take is replayed on the engine's energy path
and schedule: 5 s windows every 2 s, EMA tau 6 s, `TrendTracker` at
60 s / 0.10 per min. It runs three ways:
- **raw**: cancellation off, today's default.
- **hybrid**: cancellation on, today's code. DSP runs on raw, certification on clean.
- **clean**: the M12-04 proposal. DSP and certification both run on clean (`aec.cancel`).

Arousal is left out (emotion already reads clean audio and is M6-corrected),
so energy is the three-term renormalised `energy_score(..., None)`. Music
takes count from the canceller's first lock. Results are in
`data/m12-replay/energy-survey-1.json` and `energy-step-1.json`
(uncommitted).

**Ladder takes** (medians; L = loudness dBFS, S = certified speech
ratio, E = energy, "moving" = share of ticks where the trend is not
`stable`):

| take | lock | raw L / S / E / moving | hybrid L / S / E / moving | clean L / S / E / moving |
|---|---|---|---|---|
| C1 / C4 (reading, no music) | — | −38.7 / 0.84 / 0.566 / 0.06 · −43.2 / 0.88 / 0.555 / 0.01 | same | same (bit-identical) |
| T1-MO32 music only | 8 s | −44.5 / 0.00 / 0.253 / 0.03 | same | −51.6 / 0.00 / 0.192 / 0.08 |
| T2-MO32 | 8 s | −42.5 / 0.00 / 0.259 / 0.14 | same | −51.4 / 0.00 / 0.183 / 0.23 |
| T3-MO32 (rap) | 8 s | −45.9 / **0.23** / 0.339 / 0.36 | −45.9 / 0.00 / 0.252 / 0.00 | −50.2 / 0.00 / 0.216 / 0.12 |
| T1-MX32 / T2-MX32 | never | (unlocked: clean = raw) | | |
| T1-MX66 / MX76 | 8 / 10 s | −32.7 −33.0 / 0.77 0.57 / 0.593 0.521 / 0.04 **0.59** | raw L / 0.82 0.83 / 0.616 0.618 / 0.00 0.00 | −35.8 −36.7 / same S / 0.575 0.578 / 0.00 0.00 |
| T2-MX66 / MX76 (jazz) | 10 / 8 s | −35.4 −34.7 / 0.67 **0.00** / 0.527 **0.320** / 0.49 0.38 | raw L / 0.81 0.82 / 0.581 0.574 / 0.24 0.22 | −39.4 −39.6 / same S / 0.548 0.557 / 0.24 0.27 |
| T3-MX32 / 66 / 76 (rap) | 30 / 8 / 8 s | −40.1 −35.2 −34.4 / 0.95 0.97 0.98 / 0.614 0.633 0.645 / 0.00 0.23 0.42 | raw L / 0.80 0.86 0.84 / 0.560 0.605 0.611 / 0.06 0.20 0.05 | −41.1 −37.1 −38.3 / same S / 0.544 0.592 0.593 / 0.15 0.20 0.04 |

Mix-take energy minus the reading controls' mean (0.560):
- raw: −0.240 to +0.085;
- hybrid: 0.000 to +0.057;
- clean: −0.016 to +0.035.

The two reading controls differ from each other by 0.011, and by
4.5 dB in loudness.

**Synthetic volume step** (`--step`). A reading control (C1 or C4,
constant talk) plus a music-only take's mic (the echo alone), with that
echo's gain stepped +4 or +8 dB at 90 s, cancelled against the take's
own reference. +8 dB is roughly the 32 → 66 % move. Medians over the
60 s after the step, minus the 60 s before:

| step | loudness step raw / clean | energy step raw / hybrid / clean | trend `rising` after the step, any mode |
|---|---|---|---|
| +4 dB (6 trials) | +1.2…+1.8 / −0.2…+1.1 dB | −0.078…+0.031 / −0.027…+0.024 / −0.048…+0.023 | 0.00 in all 18 mode-trials |
| +8 dB (6 trials) | +3.0…+4.9 / +0.6…+2.4 dB | −0.128…+0.045 / −0.106…+0.022 / −0.141…+0.003 | 0.00, except raw T3 0.17 (2 trials) |

**Findings.**

1. **Most of the music's effect on energy came through `speech_ratio`,
   and M12-02 already removes it.** Raw certification swings that term
   both ways: jazz at 76 % blinds it (0.00, energy −0.24), and rap
   certifies (0.23 with nobody talking; 0.95–0.98 under reading). Hybrid,
   which is today's code with cancellation on, already reads it on the clean
   stream. The charter's "`speech_ratio` term from M12-03's
   certification" is therefore in place via M12-02, because M12-03 is
   deferred.
2. **What M12-04 still removes is a loudness bias.** In mix takes at
   66/76 %, clean loudness sits 1.9–4.9 dB under raw. In music-only
   takes the gap is 4.3–8.9 dB (2.7 dB with Atmos off). On a volume step,
   clean keeps 15–50 % of raw's loudness step. Through the 0.30 weight
   (0.40 renormalised), 4 dB is ≈ 0.03 energy.
3. **On its own, that bias does not move the trend.** No volume step up to
   +8 dB made the trend read `rising` once raw certification was out of
   it. A step of h in energy reaches the 0.10/min threshold over the 60 s
   horizon only when h ≳ 0.07, which is ≈ 9 dB of loudness alone. The raw
   T3 cases that did rise were rap certification. On this evidence, the
   DJ-feedback loop the charter names ran through certification. With
   cancellation on, the loudness path alone is below the trend's
   threshold for volume moves up to 32 → 66 %.
4. **Onset activity barely discriminates.** It reads 1.4–2.1 onsets/s on
   speech, music, mix and the Atmos-off music, raw or clean. The
   adaptive threshold (flux mean + 1.5 σ per window) makes it
   level-invariant. Clean versus raw changes it by ≤ 0.3. This is a
   finding about the `energy_score` term itself, and reweighting it is
   out of scope by M12-04's charter (a calibration event).
5. **The trend moves in clean too.** In T2 mix takes it is moving
   0.24–0.27 of the time, equal to hybrid, so this isn't loudness. The
   ladder isn't a matched-talk design: each take is a different
   reading, and the reader's level varies 4.5 dB between C1 and C4. So
   trend attribution waits for M12-05.
6. **The cost is one more `dsp.analyze` per tick:** 3.9 ms on a 5 s window,
   on a 2 s hop. The heartbeat bench still has to show it.

**Limits.** The volume step is linear by construction: speaker
non-linearity at 66/76 % is in the real takes but not in the synthetic
step. At 32 % under talk, T1/T2 never lock (the accepted B66 envelope), so
clean = raw there. Arousal is excluded throughout.

**Founder decisions (2026-10-11):** the M12-04 plan (`docs/M12-04-PLAN.md`)
is approved, with D1–D3 as recommended. Clean fields are `None` when
cancellation is off; the corpus schema is bumped; M12-05 adds a
volume-step phase.

**The diff, built.** Five additive RoomState fields (`clean_loudness_dbfs`,
`clean_activity_density`, `clean_spectral_balance`, `clean_energy`,
`clean_trend`), measured on the clean window while cancellation runs and
`None` otherwise. Every existing field is unchanged. The schema moves to
annotations v2 and overrides v3, and the mapper still reads raw `trend`.

- **Heartbeat** (`scripts/bench_cancel_heartbeat.py`, T3-MX66, 90 s per
  mode, the same protocol as M12-02 step 4). Raw: 2.000 / 2.031 /
  2.031 s, 31 ms late. Cancelling, with the clean heartbeat: 2.000 /
  2.032 / 2.032 s, **32 ms late** (step 4: 2.032 / 2.063 s, 63 ms). Every
  frame was `clean`, with 0 resyncs. That is within run-to-run variance:
  the extra `dsp.analyze` doesn't show.
- **`tuning_report.py` audit.** The report on the real corpus
  (`data/annotations`, `data/overrides`) is byte-identical before and
  after the diff. A new test feeds a mixed v1/v2 annotation and v2/v3
  override corpus, with clean fields as values and as `None`. It reports
  exactly as the old records counted twice.
- 426 tests pass.

**Founder decision (2026-10-11):** the M12-04 diff (`44e1b26`) is approved.

## 2026-10-09 (night, offline) — M12-06: reference-based dominance turns the ladder from outcome C into B66

**Setup.** Offline, on JPad, `scripts/m12_dominance_reference.py` over
the 2026-10-09 ladder takes. Per engine window (5 s, 2 s hop):
m = E(echo estimate) / E(mic), where echo estimate = mic − clean from
`aec.cancel` (causal, as committed). That is the energy fraction RTR's own
playback explains. No knots: m is already in [0, 1], and it is exactly
0 with no playback. Eligibility is as in `analyze_dominance_wav.py`
(Silero at 0.75, raw speech ratio ≥ 0.2). "Locked" excludes windows
before the canceller's first lock: replaying each take from cold reads
m = 0 until then, which a live session pays once, not per track. Results
are in `data/m12-replay/dominance-ref-1.json` (uncommitted).

| take | first lock | eligible (locked) | clean m ≤ 0.1 | bankable m ≥ 0.25 | m p10 / p50 / p90 |
|---|---|---|---|---|---|
| C1–C4 | — | 88 each | 1.000 | **0.000** | 0 / 0 / 0 |
| T1-MX32 | never | 111 | **1.000** | 0.000 | 0 |
| T1-MX66 / MX76 | 8 / 10 s | 105 / 79 | 0.010 / 0.013 | 0.990 / 0.987 | 0.52–0.58 / 0.63–0.67 / 0.70–0.77 |
| T2-MX32 | never | 115 | **1.000** | 0.000 | 0 |
| T2-MX66 / MX76 | 10 / 8 s | 100 / 19 | 0.000 / 0.000 | 1.000 / 0.947 | 0.66–0.68 / 0.85–0.96 / 1.0 |
| T3-MX32 | 30 s | 103 | 0.000 | 0.942 | 0.27 / 0.37 / 0.53 |
| T3-MX66 / MX76 | 8 / 8 s | 110 / 109 | 0.000 / 0.000 | 0.982 / 1.000 | 0.37–0.54 / 0.56–0.65 / 0.69–0.77 |

**The signed rule, applied to the new estimator.** It has no knots, so
LO\*/HI\* don't apply. The rule's tests read clean and bankable directly.

- Controls bankable ≤ 0.05: **0.000** on all four, by construction. The
  high-band share's failure (speech alone reaching the knots) can't
  happen.
- **A** needs every `MX32`/`MX66`/`MX76` take clean ≤ 0.10. T1-MX32 and
  T2-MX32 are 1.000. ✗
- **B66** needs every `MX66` and `MX76` take clean ≤ 0.10, with some
  `MX32` above. Locked: 0.000–0.013; all windows, start-up included:
  0.000–0.060. ✓
- **Outcome B66.** The envelope: *the music-aware correction engages from
  the 66 % level up. At 32 %, faint music under speech is not locked, so
  it reads as clean and is left uncorrected.* Bright music at 32 % (T3)
  does engage, once locked (30 s here). Whether this envelope is
  acceptable is the founder's decision, recorded with it.

**Founder decisions (2026-10-09):** the B66 envelope is **accepted**, and the M12-06 integration plan (reference dominance whenever cancellation runs; spectral otherwise; additive `emotion_dominance_source`) is approved.

**Findings.**

1. **The structural failure of the old proxy is gone.** Speech-only
   windows have m = 0 exactly: no reference energy, no echo estimate.
2. **At 66 % and up, mix windows are unambiguous.** 98–100 % bankable,
   and m medians 0.56–0.96, against the high-band share's 15–79 % clean
   at 76 % (FIELD-NOTES 2026-10-09, evening).
3. **The 32 % gap is the canceller's lock threshold, not the measure.**
   Faint music under speech never reaches `MIN_LOCK_COHERENCE` (0.3). So
   with no lock there is no echo estimate, and m = 0. Lowering the
   threshold would be a separate, measured change; it isn't proposed
   here.
4. **m's magnitude is probably inflated on the piano** (T2-MX66 median
   0.85, where levels suggest ~0.5). The echo estimate and the residual
   aren't uncorrelated during double talk. The M6 corrector uses the
   same m to bank (÷ m) and to correct (× m), so a consistent scale error
   cancels to first order. The rule's clean/bankable split isn't
   affected. Recorded as a known limitation.

## 2026-10-09 (night, offline) — M12-03 survey: after cancellation, certification already matches speech-only, and a residual gate would cut real speech

**Setup.** Offline, on JPad, branch `milestone-12-hear-the-room` @
`8a2ab82`, with `scripts/m12_gate_survey.py` over the 2026-10-09 ladder
takes. For each take: `aec.cancel` (as committed), then Silero over raw
and over clean. Per 512-sample chunk:
r = 10·log10(E_clean / E_echo), smoothed over 3 chunks, where the echo
estimate is mic − clean. This is the charter's first, cheapest evidence
("post-cancellation residual level against the reference level"),
measured in mic units. A chunk certifies at p ≥ 0.75 (playback
threshold). The gate would refuse a certified chunk when r < threshold.
Results are in `data/m12-replay/gate-survey-1.json` (uncommitted).

| take | certified chunks raw → clean | clean + gate at −6 / −3 / 0 / +3 / +6 dB | eligible windows raw → clean | r of certified chunks p10 / p50 / p90 |
|---|---|---|---|---|
| C1 / C3 / C4 (speech only) | 0.828 / 0.908 / 0.871, unchanged | unchanged (no playback, r = +∞) | 89 → 89 | — |
| T1 / T2-MO32, P1 (music only) | 0.000–0.002 → 0.000 | 0.000 | 0 → 0 | — |
| T3-MO32 (rap only) | **0.345 → 0.001** | 0.001 … 0.000 | **62 → 0** | 3.3 / 3.8 / 4.4 |
| T1-MX32 / MX66 / MX76 | 0.854 / 0.758 / 0.548 → 0.854 / 0.823 / 0.825 | MX76: 0.727 / 0.552 / **0.331** / 0.159 / 0.099 | 111 / 108 / 84 → 111 / 111 / 111 | MX76: −6.5 / −1.5 / 4.2 |
| T2-MX32 / MX66 / MX76 | 0.888 / 0.594 / **0.094** → 0.888 / 0.777 / **0.755** | MX76: 0.546 / 0.377 / **0.229** / 0.115 / 0.052 | 116 / 98 / 19 → 116 / 111 / 109 | MX76: −9.1 / −3.0 / 4.5 |
| T3-MX32 / MX66 / MX76 | 0.943 / 0.895 / 0.876 → 0.820 / 0.816 / 0.824 | MX76: 0.720 / 0.559 / **0.367** / 0.204 / 0.100 | 119 / 114 / 114 → 119 / 115 / 119 | MX76: −6.7 / −0.9 / 5.8 |

**Findings.**

1. **After cancellation, music-only false certification is ~0.** At most
   0.001 of chunks across four music-only takes, and no eligible window.
   That includes the rap (0.345 → 0.001), which is the failure M12-03 was
   chartered for.
2. **After cancellation, the founder's reading over music certifies like
   their voice alone.** All nine mix takes land at 0.755–0.888 certified,
   against 0.828–0.908 for C1, C3 and C4. Raw was 0.094–0.943: blinded
   under loud piano, inflated by certified rap at 32 %. Cancellation
   removes both errors.
3. **The residual-vs-echo gate would reintroduce blindness.** At 66–76 %
   the music at the mic is as loud as the voice, so real speech chunks sit
   at r ≈ 0 dB (certified-chunk medians −3.0 to +1.5 dB). A 0 dB gate
   keeps only 0.23–0.51 of certified chunks on the loud takes. Even
   −6 dB costs a quarter. Music-only gives it nothing left to remove. So
   the charter's step 1 is measured **insufficient**, and in fact harmful.
4. **The charter's step 2 (mic–reference coherence per chunk) is ruled
   out by the same fact.** Loud music is coherent with the reference
   whether or not someone talks over it, so it would refuse speech under
   loud music by construction. After cancellation, the residual music is
   the part the reference *doesn't* linearly predict, so residual
   coherence is low for speech and music alike. Not run: both arguments
   follow from measured quantities (certification at the C-level, the
   ~7–11 dB linear ceiling).

**Founder decision (2026-10-09): M12-03 is deferred as proposed below.**

**What it means for M12-03 (proposed; the founder's call).** On this
evidence, the cancellation in M12-02 already does M12-03's job for one
person reading at 32/66/76 % over three tracks. Building a gate now
would trade measured-zero false certification for measured speech loss.
Proposed: don't build a gate; carry M12-03's open question (several
people talking over vocal music, which these takes don't have) into
M12-05's pre-registered decision rule. Gate (a) has no reference-free
part to replay: the 09-30 recording has no reference, and the
reference-free features were measured ineffective (D3 survey). So its
table equals the "before" table, as reproduced by
`scripts/m12_partf_replay.py --gate none`.

## 2026-10-09 (late evening, offline) — M12-02 first canceller on the ladder captures: the rap stops certifying, the blinded reading comes back

**Setup.** Offline, on JPad, branch `milestone-12-hear-the-room` @
`fcead9d`: `src/sensing/aec.py` (DelayTracker + numpy MDF; constants
as committed) driven by `scripts/m12_aec_eval.py` over every
2026-10-09 ladder take. Raw = the mic WAV. Clean = the canceller's
output, causal, with the reference from the take's `.ref.wav`.
"Eligible" = 5 s windows with speech ratio ≥ 0.2 at the 0.75 playback
threshold, the engine's certification during playback. ECAPA
similarity is the cosine between a take's mean speaker embedding and the
founder's C1 embedding. Results are in `data/m12-replay/aec-eval-1.json`
(uncommitted).

| take | ERLE, music-only (dB) | eligible raw → clean | ECAPA to C1 raw → clean | relocks / divergence resets | echo tail (ms) |
|---|---|---|---|---|---|
| C1, C4 (no playback) | — | 89 → 89, **bit-identical** | — | 0 / 0 | — |
| T1-MO32 | **7.3** (ceiling 7.0–7.2) | 0 → 0 | — | 4 / 2 | 176 |
| T2-MO32 | 6.8 (ceiling 8.5–10.7) | 0 → 0 | — | 1 / 0 | 192 |
| T3-MO32 (rap, nobody talking) | 4.2 (ceiling ~7) | **62 → 0** | — | 4 / 0 | 173 |
| P1 (transport) | 7.8 | 0 → 0 | — | 2 / 0 | 151 |
| X Atmos off | 2.9 | 0 → 0 | — | 3 / 2 | 167 |
| T1-MX32 / MX66 / MX76 | pause 3.6–5.6 at 66/76 | 111→111 / 108→111 / **84→111** | 0.84→0.85 / 0.76→0.79 / 0.70→0.75 | 1 / 3–4 | 181–203 |
| T2-MX32 | never locked (piano under speech, coherence < 0.3) | 116 → 116 | 0.87 → 0.87 | 0 / 0 | — |
| T2-MX66 / MX76 | pause 6.5 / 4.0 | 98→116 / **19→113** | 0.68→0.73 / 0.67→0.69 | 1–3 / 1 | 176–200 |
| T3-MX32 / MX66 / MX76 | pause — / 2.1 / 6.5 | 119→119 / 114→112 / 114→119 | **0.60→0.74 / 0.24→0.62 / 0.13→0.63** | 1 / 9 / 1 | 163–195 |

CPU: 0.066–0.100 s per audio second on one core (7–10 % of real time).

**Findings.**

1. **The rap alone stops certifying as speech:** T3-MO32 drops from 62
   eligible windows to **0**. That is the 2026-09-30 failure (vocal music
   passes the playback gate and becomes a voice), removed by cancellation
   alone, with no gate change. This happens at an ERLE of only 4.2 dB, so
   the VAD's belief in the rap is fragile once the record is partly
   subtracted.
2. **The blinded reading comes back:** T2-MX76 (founder reading over the
   loud piano) rises from 19 eligible windows to **113** of 116, and
   T1-MX76 from 84 to 111. This is the over-gating failure from the ladder
   entry, undone. RTR could hear the room under loud music again.
3. **The speaker model hears the founder's voice as closer to their C1
   voice on every mix take.** Under the bright track the raw embedding was barely the same
   person (0.13 at 76 %, 0.24 at 66 %), and clean brings it to 0.62–0.63.
   This is the headcount side of the 2026-09-30 and 2026-10-08 collapses:
   music-contaminated segments scatter or merge as "voices".
4. **ERLE sits at or below the linear ceiling, as predicted.** T1 7.3 dB
   meets its ceiling; T2 (6.8 vs 8.5–10.7) and T3 (4.2 vs ~7) fall short.
   T3 had 4 re-locks through its alignment steps. In mix takes, the few
   speech pauses give 2–6.5 dB at 66/76 %. So the canceller removes a
   few dB of music, and that turns out to be enough for findings 1–3.
5. **Silence is untouched:** C1 and C4 come out bit-identical, as
   designed.
6. **The tracker is the weak part.**
   - T3-MX66 re-locked 9 times and ended on a wrong lag (−117 ms; that
     take's other estimates sat near −172 / −190). Under heavy double talk
     with alignment steps, coherence-scored candidates flap.
     **Correction (same evening):** it didn't flap. An independent
     per-window GCC check (10 s windows) shows that take's alignment
     really slipped about six times, −186 → −119 ms. The tracker followed
     correctly and ended at −117 ms against GCC's −119. The real cost was
     that each re-lock reset the learned filter; the robustness pass
     (`84567a1`) addresses that.
   - Divergence resets fired 1–4 times on most loud mix takes and on two
     music-only takes. The guard worked, but each reset costs
     re-convergence.
   - T2-MX32 never locked: soft piano under speech, coherence < 0.3. That
     is the right call (there was little to cancel, and the raw take was
     already fine).
7. **Echo tail 151–203 ms**, against a span of 208 ms. The fitted tails
   reach the end of the filter, so the room's tail may be longer than the
   span. A longer span is a measured option, not a given.

**Caveats.** One speaker; the founder reading aloud (C3's animated style
wasn't run with music). One room position. Eligibility counts
certification, not correctness: "clean" isn't proven to certify only the
founder, though ECAPA moving toward C1 says more of the certified audio
is the founder's voice. No live run: the engine still reads raw.

**Re-run after the robustness pass** (`84567a1`; `data/m12-replay/aec-eval-2.json`):

| | first run | after the pass |
|---|---|---|
| divergence resets, all takes | 19 | **0** (8 rollbacks to the last good filter) |
| re-lock action | always reset | chosen per re-lock by 0.5 s test: mostly **shift** (T3-MX66: 7 of 9) |
| T3-MO32 eligible raw → clean | 62 → 0 | 62 → **0** |
| T2-MX76 eligible raw → clean | 19 → 113 | 19 → **109** |
| ECAPA to C1, clean, T3-MX66 / MX76 | 0.62 / 0.63 | **0.68 / 0.65** |
| ERLE, music-only T1 / T2 / T3 | 7.3 / 6.8 / 4.2 dB | 7.3 / 7.0 / 4.3 dB |
| controls | bit-identical | bit-identical |
| CPU, s per audio s | 0.066–0.100 | 0.089–0.160 |

ERLE barely moves, which confirms the 7–11 dB ceiling is JPad's path, not the
tracker. T1-MX32 no longer locks: the confirmed first lock declines when the
founder's voice dominates faint music, so that take passes through raw, as it
already read fine. CPU rose. Profile it before gate (c).

**Step 4 built** (`0353bb0`; founder-approved diff, including the separate clean-path signatures file): `CleanSource` and `RTR_PLAYBACK_CANCEL_ENABLED` (default off).
The streaming canceller reproduces the offline output bit for bit, both on three real
takes and through ring plumbing fed in 30 ms chunks.

**Heartbeat check** (`scripts/bench_cancel_heartbeat.py`, T3-MX66 replayed in real time
from files with no mic, real emotion and headcount workers, 90 s per mode):

| mode | tick interval p50 / p95 / max | latest tick |
|---|---|---|
| raw | 2.000 / 2.031 / 2.031 s | 31 ms late |
| cancelling | 2.000 / 2.032 / 2.063 s | 63 ms late (every frame `clean`, 0 resyncs, no errors) |

p95 is unchanged, and the worst tick was 3 % of a hop late. The engine's absolute
schedule keeps lateness from accumulating. This is one 90 s run per mode; gate (c)
repeats it alongside the `bench_headcount.py --fallback` row.

**Founder decisions (2026-10-09, after this entry):** all four below are approved, and the ReferenceSource diff (`1bd14e6`) is approved.

**What it decides (proposed; founder's call):**
- The numpy MDF is worth integrating; no library evidence event is
  needed yet.
- The residual suppressor is not needed for the certification payoff.
- The tracker needs a robustness pass, against flapping and resets,
  before or as part of engine integration (step 4).
- The 12-minute top-up is not needed now. M12-05's live session will
  measure cancellation on and off at 66/76 % anyway.

## 2026-10-09 (evening, 17:49–~19:30) — dominance ladder + M12-01 probe on JPad: outcome C, the proxy can't separate; the loopback is post-Atmos and pre-volume; rap certifies with nobody talking

**Setup.** Founder alone, run under `docs/DOMINANCE-LADDER-RUN-SHEET.md`
as extended for M12-01 (decision D4) and signed 2026-10-09 (tolerances
0.05 / 0.10; `MX66` added; B split into B66 / B76). JPad, branch
`milestone-12-hear-the-room`. Every take used `capture_room_wav.py
--reference`, so there was one mic stream through `MicSource` and the
WASAPI loopback beside it in the same process. No dashboard was running.
Claude checked each take's files before the next. Captures are in
`data/captures/ladder-20261009-*` (uncommitted): `.wav`, `.ref.wav` and
`.json` for each take, plus `-result.json` (dominance) and
`-reference.json`.

Fixed conditions (founder, before C1):

| setting | value |
|---|---|
| Mic Audio enhancements | off |
| Lenovo Vantage mic noise cancelling | off |
| Voice Clarity / Studio Effects | not reported |
| Mic input volume | 34 % |
| Dolby Atmos for Speakers | **on**, mode **Dynamic** (off only for take 18, then back on; "Dynamic" afterwards not reconfirmed) |
| Speaker audio effects | device default effects |
| Spotify | equalizer flat; Normalize volume on, level Normal; volume 100 %; repeat-one |
| Power | plugged in; Windows power mode Best performance |
| Do Not Disturb | on (required by the sheet) |
| Positions | N = 0.6 m, F = 1.5 m, laptop centre of room |

Tracks: T1 *Welcome To New York (Taylor's Version)* (212.6 s); T2
*Georgia On My Mind*, Oscar Peterson Trio (224.0 s); T3 *Surround Sound*,
JID ft. 21 Savage & Baby Tate (229.9 s). Exact URIs are in the run sheet.

**Deviations.** T2-MX32 was first read at F by mistake (founder caught
it). That take is kept as `T2-MX32-atF` with its sidecar annotated, and
the take was redone at N. C4 came out 4–5 dB quieter than C1 at every
percentile, with a similar pause share: a softer or more distant voice
after ~70 min. The founder kept C4 as is, and the rule's drift clause
covers it (below).

**Part 1 — the dominance ladder** (`analyze_dominance_wav.py`, eligible
windows: speech ratio ≥ 0.2 at the 0.75 playback threshold):

| take | eligible / windows | p50 | p95 |
|---|---|---|---|
| C1 speech N | 88 / 88 | 0.0138 | 0.0225 |
| C2 speech F | 88 / 88 | 0.0071 | 0.0135 |
| C3 animated N | 88 / 88 | 0.0200 | **0.0278** |
| C4 speech N (repeat) | 88 / 88 | 0.0139 | 0.0195 |
| T1-MX32 / MX66 / MX76 | 111 / 109 / 84 | 0.0179 / 0.0269 / 0.0241 | 0.0253 / 0.0462 / 0.0385 |
| T2-MX32 / MX66 / MX76 | 115 / 100 / **19** | 0.0140 / 0.0123 / 0.0147 | 0.0232 / 0.0324 / 0.0694 |
| T3-MX32 / MX66 / MX76 | 118 / 113 / 113 | 0.0232 / 0.0418 / 0.0445 | 0.0335 / 0.0620 / 0.0655 |
| T1 / T2 / T3 music-only, 32 % | 0 / 0 / **61** of 111 / 115 / 118 | — / — / 0.0405 | — / — / 0.0646 |

Music-only high-band share at the mic, all windows (not just eligible):
T2 0.008, T1 0.027, T3 0.042 (median). So the three picks span mellow
to bright as intended.

**The rule, worked.** LO\* = worst control p95 = **0.0278** (C3). HI\* =
pooled p50 of the `MX76` mix windows = **0.0316**.

- HI\* > LO\*: yes, by 0.0038.
- Controls at (LO\*, HI\*): bankable C1 0 / C2 0 / C3 0.034 / C4 0, all
  ≤ 0.05. ✓
- **A** needs every `MX32`/`MX66`/`MX76` take clean ≤ 0.10. At (LO\*,
  HI\*) the `MX32` takes are clean 1.000 / 0.991 / 0.771. ✗
- **B** needs every `MX76` take clean ≤ 0.10. They are clean 0.667 /
  0.789 / 0.150. ✗ (so neither B66 nor B76)
- **C**: no scored pair keeps the controls ≤ 0.05 bankable while
  keeping every `MX76` take clean ≤ 0.10. The config defaults
  (0.05 / 0.30) put `MX76` clean at 1.000 / 0.947 / 0.991. The knots in
  force (0.022 / 0.050) put it at 0.524 / 0.789 / 0.106, with C3
  bankable 0.034. (LO\*, HI\*) is as above. **True.**
- Drift clause: C1 p95 0.0225 vs C4 0.0195, a difference of 0.003,
  against a C1–C3 spread of 0.0143. **Not drifting**, so the verdict
  needs no exclusions.

**Outcome C. Change no knots.** On this mic, the high-band *share*
cannot separate speech from speech over music. Even the bright track at
76 % leaves 15 % of mix windows reading as clean, and the mellow track
reads clean almost everywhere. This is 2026-09-06 finding 1's structural
prediction (speech dilutes the ratio), now measured across three tracks
and three volumes. `.env`'s provisional knots and `config.py`'s defaults
both stay as they are.

**Part 2 — M12-01 probe** (`analyze_reference.py`):

1. **The loopback is tapped after Dolby Atmos.** Atmos off vs on
   (T1, 32 %): the reference fell **10–15 dB in every octave**, more in
   the bass (63 Hz −15.6, 125 Hz −14.2, 4 kHz −11.1 dB). The reference
   is what the speakers are fed, Atmos included, so the canceller need
   not learn Atmos.
2. **Atmos is a first-order capture variable.** With it off, the music
   reached the mic **9 dB quieter** (−52.2 vs −43.1 dBFS), and its
   high-band share rose **4×** (0.096 vs 0.023). Every signature and
   knot measured with Atmos on belongs to that capture path. That
   confirms the "Atmos stays on" doctrine.
3. **The loopback is before the Windows volume slider.** Reference level
   was −11.9 dBFS for T1 at 32, 66 and 76 % alike (T2 −17.2, T3 −11.8 at
   every level). The reference says *what* plays, not *how loud* the room
   hears it, so gain must be estimated from the mic.
4. **JPad's output tops out between 66 % and 76 %.** Mic level in the
   pauses between sentences (p10 of 0.5 s windows), 66 → 76 %: T1 −35.4
   → −35.1, T2 −41.1 → −40.8, T3 −38.3 → −37.5 dBFS, so under 1 dB.
   From 32 → 66 % it rose 2–6 dB. The founder confirmed the slider read
   76 %. With Atmos Dynamic, **76 % is not louder than 66 % on this
   laptop.** That bears on the 66 % / 76 % room-size levels.
5. **No clock drift; occasional alignment steps.** Within a take, the
   GCC-PHAT delay held to an IQR ≤ 0.4 ms in 12 of 16 music takes over
   2–4 min. Four (T2-MX76, T3-MO32, T3-MX66, P1) show discrete steps of
   15–30 ms between steady plateaus. In T2-MX76, the steps coincide with
   irregular loopback block arrivals (~44 s, ~67 s); the 1 s log can't
   prove which stream slipped. Per-take median delays (−74 to −217 ms)
   mostly reflect each take's stream-start offset, so a cross-take
   "session drift" is not measurable from them. The arrival-time clock
   logs give −300 to +240 ppm, which contradicts the sub-ms within-take
   stability. They measure delivery jitter, not sample clocks, so don't
   use them for drift. **M12-02 must track alignment continuously**; a
   fixed delay will not hold.
6. **Transport (P1): the reference follows Spotify within 1.4 s.** Play,
   pause, play, skip, pause were pressed at 10 / 40 / 55 / 85 / 130 s.
   The reference changed at 11.4 / 41.1 / 55.4 / 85.9 / 131.4 s,
   including human reaction and Spotify's fades. That is inside one 2 s
   hop, and far quicker than the controller's 5 s playback poll.
7. **Silence is exact zeros.** Every control's reference read
   −120 dBFS (digital zero), consistent with the earlier silent
   self-test.

**Part 3 — M12 certification evidence, from the ladder's own counts.**

- **Rap certifies as speech with nobody talking.** T3 music-only at
  32 %: **61 of 118 windows eligible** (speech ratio ≥ 0.2 at the 0.75
  threshold), against **0** for T1 and **0** for T2. That is the
  2026-09-30 mechanism on a second vocal hip-hop track.
- **Loud piano blinds certification.** T2 at 76 % with the founder
  reading: **19 of 116** windows eligible, against 115 at 32 % and 100 at
  66 %. That is the over-gating failure M12-03's risk notes name (M5,
  "blindness, not phantoms"), here caused by the music masking the
  voice, not by a gate.

**What this decides.**

- **Knots: none change** (outcome C). Per the rule: file a REQUIRES-REVIEW
  item to replace the proxy. Filed as **ROADMAP M12-06**, because the
  reference measured here is the natural replacement: playback level is
  known from the mic-vs-reference relationship, not guessed from a
  spectral share.
- **Still the founder's decision (rule, outcome C):** whether
  `RTR_MUSIC_AWARE_ENABLED` stays on meanwhile. Measured cost of the
  knots in force: speech-only controls bank pull samples in 3.4 % of C3's
  animated windows (0 % for C1, C2, C4). In mix, they bank on 0–84 %
  of windows depending on track and level, so the correction engages
  mostly on bright music at 66 %+.
- **M12-01 acceptance** (delay, drift and reference level at both
  volumes; transport within one hop): met, with the steps in 5 as the
  open item.

**Founder decisions, same evening.** `RTR_MUSIC_AWARE_ENABLED` **stays on** while M12-06 is built (the outcome C question), at the measured cost above. The reference-capture diff (`75d94ab`) is approved.

**Caveats.** One speaker (the founder), reading aloud except C3. One mic
position (centre of room). Atmos "Dynamic" was not reconfirmed after
take 18. C4 was softer than C1, within the drift tolerance.

## 2026-10-09 (evening, offline) — M12 starts: no loopback in the current audio stack; the 09-30 replay is now reproducible from the repo; cheap reference-free features detect music, not the record's vocals

**Setup.** No mic and nobody in the room: device listing and offline
analysis only, on JPad, branch `milestone-12-hear-the-room`.
`docs/M12-PROPOSAL.md` decisions D1–D4 were approved by the founder the
same evening.

**1. The playback reference needs a new dependency (M12-01).** Listing
devices only, with no stream opened:

- `sounddevice` 0.5.6 bundles PortAudio "V19.7.0-devel". It exposes no
  WASAPI loopback device, and `WasapiSettings` has no loopback option.
  JPad has no "Stereo Mix"-style input; the WDM-KS inputs are unnamed
  endpoints.
- `soundcard` 0.4.6 lists `'Speakers (Cirrus Logic XU (with APO
  Extensions))'` as a 2-channel loopback.

Evidence event, per D1: a fresh venv from `pip install -e .[dev]`
resolved `soundcard` 0.4.6 with numpy 1.26.4, torch 2.2.2+cpu and
sounddevice 0.5.6. `pip check` was clean, 383 tests passed, the loopback
was listed, and all four libraries imported together in one process. It
is pinned in `pyproject.toml`
(`soundcard>=0.4.6,<0.5; sys_platform == 'win32'`) with provenance. No
`src/` code uses it yet.

**2. Gate (a) has a committed harness.** `scripts/m12_partf_replay.py`
mirrors the 09-30 session's JPad config (stated in its docstring) and adds
a gate hook at the certification point. With `--gate none` it reproduces
`data/partf-replay/faithful.jsonl` exactly: **830 rows, 0 differing
fields**. Its per-segment table equals the FIELD-NOTES 2026-09-30 (night)
"faithful" column on every row:

| segment | buckets (none gate) | certified ratio | frag |
|---|---|---|---|
| vocal hip-hop | solo 117 / pair 23 / `3` 3 | 0.79 | 0.80 |
| instrumental hip-hop | solo 43 / pair 10 | 0.45 | 0.89 |
| big band | pair 40 / solo 2 | 0.46 | 0.81 |
| no music (skip gap) | solo 22 | 0.77 | 0.78 |
| manual Hip-Hop/mid | solo 66 / pair 50 | 0.80 | 0.80 |
| jazz | pair 152 / `3` 108 / `4` 23 / solo 59 | 0.55 | 0.62 |

**3. Cheap reference-free features detect music, not the record's
vocals (M12-03, D3).** `scripts/m12_chunk_survey.py` streams Silero
exactly as the engine does and computes eight model-free features per
512-sample chunk: VAD `p`, `hi` (> 2 kHz share), `lo` (< 300 Hz share),
spectral `flat`ness, `flux`, `beat` periodicity over 5 s, `p_sd` over
1 s, and relative `lvl`. That is 52,000 chunks, 32,332 certified at the
session's thresholds, in 42 s. The only contrast this recording offers
is certified chunks in the no-music gap (room speech only, n = 1,057)
against each music segment's certified chunks (room speech plus whatever
music certified). Three people talked throughout, so there is no
per-chunk truth.

AUC against the gap (0.5 = indistinguishable):

| segment | hi | lo | flat | beat |
|---|---|---|---|---|
| vocal hip-hop | 0.75 | 0.28 | 0.68 | 0.71 |
| instrumental | 0.69 | 0.14 | 0.59 | 0.62 |
| big band | 0.73 | 0.16 | 0.65 | 0.71 |
| manual Hip-Hop/mid | 0.75 | 0.23 | 0.70 | 0.87 |
| jazz | 0.60 | 0.20 | 0.51 | 0.81 |

Each feature's threshold was set at 5 % false refusal of the gap's room
speech. Share of each segment's certified chunks that the threshold
would refuse:

| feature | vocal hip-hop | instrumental | big band | manual Hip-Hop | jazz |
|---|---|---|---|---|---|
| hi | 6 % | 4 % | 4 % | 6 % | 4 % |
| lo | 15 % | 36 % | 26 % | 16 % | 26 % |
| flat | 9 % | 3 % | 2 % | 7 % | 1 % |
| beat | 25 % | 14 % | 27 % | 56 % | 46 % |

Findings:

- **Every feature separates music on from music off, roughly evenly
  across genres. None singles out vocal hip-hop**, the segment where the
  VAD certified the record. RTR already knows music is on
  (`playback_active`), so a music-presence detector adds nothing at the
  certification point.
- `lo` points the wrong way for the rap problem: it refuses more under
  the instrumental (36 %) than under vocal hip-hop (15 %).
- `beat` is a rhythmic-music detector. It would refuse half the certified
  chunks under jazz and the hip-hop playlist, where three people were
  really talking. That is M5's "blindness" failure, built in.
- The high-band share (the M6 dominance proxy) separates least at a
  usable false-refusal rate (4–6 %). That matches 2026-09-30 (late
  night): speech alone reaches the provisional knots.

**What this decides, and what it doesn't.** On this recording, a cheap
per-chunk reference-free gate isn't worth building: the reference-free
fallback in M12-03 is not "a threshold on a spectral feature". That
supports the proposal's order: the reference capture (M12-01) and
reference-based signals (residual and coherence, M12-02/03) first. The
classifier option stays third, as chartered. Not tested: end-to-end
replays with any of these as gates. Each table above shows the gate would
refuse too little of the rap or too much of the talk to be worth the
8 minutes. Not shown: whether a model (a speech/music classifier) can
separate rap from talk. That is the charter's step 3, only if steps 1–2
are measured insufficient.

**Files** (`data/` is gitignored, uncommitted): `data/m12-replay/none.jsonl`
(no-gate replay), `data/m12-replay/chunk-survey.npz` (per-chunk features,
segment, certified).

**4. Loopback self-tests (founder-approved; nothing written to disk).**
Five seconds each, `soundcard` on its own thread
(`scripts/loopback_reference.py`, as `capture_room_wav.py --reference`
uses it):

- **Music playing.** Spotify was still playing the DJ's queue after the
  M8 gate. 5.00 s of audio arrived in 5.02 s; the longest wait for a
  100 ms block was 110 ms; the loudest block was −8.7 dBFS.
- **Spotify paused.** 50 blocks, 5.00 s in 5.03 s, at most 125 ms apart,
  **all exact zeros**, and the thread exited on stop. So WASAPI loopback
  on JPad does not stall in silence, and silence in the reference is
  unambiguous (digital zero, not a noise floor).

Opening took ~0.5 s. The founder's ladder picks (2026-10-09): T2
*Georgia On My Mind* (Oscar Peterson Trio, 3:44), T3 *Good Life* (Kanye
West ft. T-Pain, 3:27); URIs in the run sheet. Later the same evening the
founder replaced T3 with *Surround Sound* (JID ft. 21 Savage & Baby Tate,
3:50): "a little faster, stronger beat and drums and more speech", which
means denser drums for the high band and more rap for M12. Windows volume was set to
66 % at the time of the silent test (no effect on a silent loopback).
The session sets volume per take.

## 2026-10-09 (afternoon, 15:45–15:59) — M8 gate part (c), live smoke on JPad: the wiring holds; M8 PASSES (founder call)

**Setup.** Founder alone, run under `docs/M8-TEST-PLAN.md` part (c), on
JPad, branch `milestone-8-trust-engine` @ `c374152`. Config is this
machine's `.env` unchanged: `RTR_MUSIC_AWARE_ENABLED=1`, knots
0.022/0.050 (PROVISIONAL), `RTR_VAD_PLAYBACK_THRESHOLD=0.75`, headcount
interval 2.0, rescue off, mic pinned to `Microphone Array on SoundWire D`.
The founder's assessment variables: **room** one person, small room;
**volume** per the run sheet (Windows 32 %, Spotify 100 %, Atmos on, mic
input 34 %; no deviation reported); **song decisions** below.

The dashboard ran in its own PowerShell window with the log redirected to
`data/sessions/m8-gate-2026-10-09.log`. `scripts/record_frames.py` ran in
a second window and wrote `data/sessions/m8-gate-2026-10-09.frames.jsonl`
(400 frames, 15:46:00–15:59:18). Both are uncommitted. Before the founder
opened the page, Claude confirmed the port-8000 server was this launch's
own child process (launcher 27572 → venv python 47480 → server 29848, all
created 15:45:54), per FIELD-NOTES 2026-09-06. Two false starts were
caught on the way: the first launch never ran (no log was created), and a
second window was given the dashboard command and refused the open log
file. Neither reached a running process.

The founder's timeline: talking from 15:49:15; DJ started a track by
itself at 15:49:45 (log: `play` 15:49:43); **Skip** 15:54:15; **pause in
the Spotify app** 15:56:17, then quiet ~15 s, talking again 15:56:45;
music restarted by itself 15:57:05 (log: `play` 15:56:59); Ctrl+C in both
windows 15:59:15.

**The checks.**

| # | Check | Result |
|---|---|---|
| 1 | No exceptions in the log | **PASS.** No traceback, `ERROR` or exception lines in 13 min |
| — | Statuses ready | **PASS.** Emotion and headcount `ready` by 15:46:02, 399 of 400 frames |
| — | Mic alive (09-06 dead-mic check) | **PASS.** Loudness −73.2 to −25.0 dBFS |
| 2 | Clean shutdown (M8-07) | **No traceback.** The final flush is **not confirmable**: the signature file's last write (15:59:13) predates the last frame (15:59:18), so it was a throttled periodic save. The stop's flush either had nothing dirty or did not run; the log can't tell which. The offline tests cover it |
| 3 | Banking | **PASS.** Pull refs 1,312 → 1,326; tracks 79 → 84; one new track banked 8 pull samples live |
| 4 | Corrections, "hearing through music" chip | **PASS.** 22 corrected frames from 15:53:44, all `basis: pull`, refs climbing 3 → 8 as samples banked; the chip renders whenever a correction is present |
| 5 | Headcount | **Behaves as before (charter); fails the plan's stricter wording.** See finding 1 |
| 6 | M8-03 binding (`record_frames.py --check`) | **PASS at the track boundary**: 146 readings, 2 corrected frames across the skip, both naming the reading's own track. **After-stop: not measured** (0 frames). See finding 2 |

Headcount by phase (frames):

| Phase | Buckets |
|---|---|
| before music (to 15:49:45) | solo 18 (95 frames before the first reading) |
| first tracks (to the skip) | solo 50 / **pair 79** / **`3` 6** |
| after the skip (to the pause) | solo 34 / **pair 27** |
| paused | solo 24 |
| music again | solo 61 / pair 6 |

The DJ made 15 selections, for cells `solo` ×10, `pair` ×4 and `3` ×1.
All are jazz except the single `3` pick, Drake's *Privileged Rappers*:
the phantom bucket choosing the music. The `pair` cell drove
selections 15:52:17–15:54:53.

**Findings.**

1. **One person read as `pair` and `3` under jazz.** This is the known
   2026-09-30 mechanism: music the playback gate only half-rejects
   certifies as speech. That replay showed jazz driving `pair`/`3` with
   the same knots. M8 does not touch the headcount path, and the 07-15
   replay reproduces 126 / 110 / 45 on M8 code. So the charter's "headcount
   behaving as before" holds. The run sheet's check 5 said "reads `solo`
   for one person". That was stricter than the charter and wrong given
   09-30, and it fails as written. Recorded here instead of being reworded
   after the fact. Owner: M12 (M12-03, playback-aware certification). It
   also bears on the dominance ladder.
2. **M8-03 after a stop was not exercised.** At the pause, the playing
   track (the relinked "Giant Steps", see 3) had 2 pull refs and 2
   standalone refs, one short of `min_refs` 3, so its readings carried the
   discount floor, not a correction. With nothing corrected, there was
   nothing to bind across the stop. The track-boundary half was measured
   and passed. The stop half is covered offline
   (`test_playback_stop_keeps_a_music_reading_corrected`, the frame-check
   unit tests). To measure it live: pause while the chip is showing.
3. **Spotify relinked a track.** At 15:54:19 "started 'Giant Steps', but
   the provider reports id …1ZXu0ib26kWfQQngREMcU2 for requested
   …47vmcuvMWFIsMaiHFIGSIu". This is market relinking. The signature store
   now holds both ids (1 standalone ref on the requested id, 2 + 2 on the
   played one), so evidence for one recording splits across two keys. It
   is logged at INFO and harmless to the run. File it if it recurs.
4. **Playlist gaps (aside).** "No mapped playlist" for Jazz/high (×2) and
   Hip-Hop/low (×1): the founder's local `playlists.json` has no such
   tiers.

**Verdict: M8 PASSES** (founder, 2026-10-09). Part (a): 383 passed. Part
(b): the 15:01 re-run is back on the 09-06 row, with the branch within
`main`'s spread. Part (c) meets the charter's criterion: statuses ready,
chip fires during playback, no exceptions, corrections and banking
working, and headcount as before. Recorded caveats: check 5 as worded,
the shutdown flush not confirmable live, and M8-03's stop half not
measured live.

## 2026-10-09 (afternoon, offline) — M8 gate parts (a) and (b) on JPad; the 07-15 replay still reproduces; M8-05 shelved on a measurement

**Setup.** No mic and nobody in the room: everything here is offline, on
JPad, branch `milestone-8-trust-engine` (pushed). `main` @ `ae9775f` is the
comparison tree, checked out as a scratch worktree. Work done on the branch
today, in order: M8-01 (characterization test, then extraction into
`src/sensing/music_aware.py`), the `_tick(now, wall)` seam (founder option
(i)), M8-02 (`tests/test_engine.py`), M8-04, M8-06, M8-09, M8-08, M8-10,
M8-07 (founder-approved plan), M8-03 (founder-approved plan and diff,
option (a)), and `scripts/record_frames.py` (founder-approved). M8-05 was
shelved; see below.

**Part (a), offline suite: PASS.** 383 passed, about 8–10 s on JPad, no
models, no network. That is 317 on `main` at branch time plus 66 new tests.
`tests/test_engine.py` has one test per M8-02 acceptance bullet. The suite
is slower than the "~4 s" CLAUDE.md quotes: it was 6.7–7.4 s on `main`
before M8, and the additions put it at 8–10 s. The largest single
addition is the M8-07 two-thread stop loop.

Sensitivity was checked by deliberate mutation, not assumed. Seven
boundary mutations of the frozen pre-refactor copy are each detected by
the characterization script (now a permanent test). Six mutations of
`music_aware.py` and five of `_tick` each fail `tests/test_engine.py`. The
new resampler, token, pause, shutdown and M8-03 tests each fail on the
code they replaced.

**Part (b), benchmark regression row.** `bench_headcount.py --fallback`,
alternating trees, each run importing its own `src` (`PYTHONPATH`; the
script has no path setup of its own, so without it both trees ran the
editable install's code, which was caught and re-run):

| Run, 14:51–14:52 | headcount contended mean / p95 | emotion overall mean / p95 |
|---|---|---|
| `main` #1 | 0.33 / 0.38 s | 0.44 / 0.57 s |
| branch #1 | 0.30 / 0.32 s | 0.43 / 0.48 s |
| `main` #2 | 0.29 / 0.30 s | 0.41 / 0.45 s |
| branch #2 | 0.29 / 0.30 s | 0.43 / 0.51 s |
| README JPad row, 2026-09-06 | 0.23 / 0.25 s | 0.35 / 0.39 s |

Findings:

1. **The branch sits inside `main`'s spread on every column.** That is the
   like-with-like comparison, and it passes.
2. **Both trees ran about 0.06–0.10 s slower than the 09-06 row.** `main` is
   equally slow, so it is the machine's state today, not M8 code. The run
   followed an 8-minute ECAPA replay, and power and thermal state were not
   recorded. The 09-06 row is a single run, so its own variance is
   unknown. Against that row, (b) is **not settled**: a re-run on a cold,
   idle, plugged-in JPad settles it. All verdicts stay PASS by a wide
   margin: headcount p95 ≤ 0.38 s against JPad's 1.66 s budget.
3. **The benchmark cannot see M8's refactor.** It times the headcount and
   emotion workers directly and never imports `engine.py` or
   `music_aware.py`. So (b) guards the machine and the models, not the
   orchestration. Tick cost is not benchmarked anywhere.
4. **The script still carries the Mac's budget.** `HEADCOUNT_BUDGET_S =
   1.37` ("2.0 s hop minus emotion's 0.63 s solo floor") and its PASS line
   recommends the Mac's `RTR_HEADCOUNT_MIN_INTERVAL_S=4.0`. JPad's budget
   is 1.66 s (README). The stricter number still passes, so nothing was
   changed here. Filed as a finding for ROADMAP M10-05 (single source of
   truth for replay constants).

**Part (b) re-run, 15:01–15:02: PASS.** Founder asked for a cold-machine
re-run. JPad was not truly cold: on AC, charging (42 %), 98.4 h since the
last boot, Balanced power plan, and ~18 % background CPU (20 s mean;
samples 10–26 %) from open apps. But nothing heavy had run for ~30 min.
Three alternating rounds:

| Run | headcount contended mean / p95 | emotion overall mean / p95 |
|---|---|---|
| `main` #1 / #2 / #3 | 0.23 / 0.25, 0.24 / 0.26, 0.25 / 0.28 s | 0.34 / 0.38, 0.34 / 0.39, 0.33 / 0.38 s |
| branch #1 / #2 / #3 | 0.26 / 0.28, 0.26 / 0.28, 0.24 / 0.25 s | 0.33 / 0.37, 0.35 / 0.40, 0.33 / 0.38 s |

Both trees are back on the 2026-09-06 row (0.23 / 0.25; 0.35 / 0.39),
which confirms the earlier slowdown was machine state after the replay.
The branch overlaps `main` on every column. README M8 gate section added,
marked in progress.

**The 2026-07-15 gate-WAV replay reproduces on M8 code.**
`scripts/m7_replay_session.py data/captures/m7-gate-2026-07-15.wav` at
`4e15b17` (headcount code identical to `main`): rescue off **solo 126 /
pair 110 / `3` 45**, rescue on 4/6/8 on **137 / 281** hops. That is
identical to the recorded result and to the 2026-09-30 JPad replay.

**M8-05 shelved (founder, 2026-10-09) on a measurement.** It was measured
before any code change, with `HeadcountEstimator` defaults, n mutually
distant 192-d embeddings, speech ratio 0.9 and −25 dBFS. Every singleton
falls below the min-mass floor (raw 1, fragmentation 1.00, smear 1). For
every n from 3 to 40, today reads crowd weight 0.686 / log2 5.51; the
specced None read 0.000 / 0.00, which is solo. The charter's premise
("masked because count_pressure and smear are ~0") is false, and the
change would have inverted loud fragmented crowds to solo. The evidence
is in ROADMAP's ledger (Finding 3), and the behavior is pinned in
`tests/test_headcount.py`.

**M8-10.** A fresh venv (`pip install -e .[dev]`; it resolved starlette
1.7.0, fastapi 0.143.0, httpx2 2.13.1) passed the full suite both with
`httpx2` and with it uninstalled (one `StarletteDeprecationWarning`).
`httpx2` is kept as Starlette's named path forward, and the
`pyproject.toml` comment now says what is true.

**`record_frames.py` smoke.** A synthetic-source dashboard on port 8011
ran with playback off and every data path redirected to the scratchpad:
no mic, no Spotify, real data files untouched. The recorder wrote 14 state
frames and `--check` ran. Synthetic audio produces no emotion readings,
so the check had nothing to bind. The live part (c) is its real test.

**Open.** Part (c), the 10-minute live smoke, is founder-run on JPad per
`docs/M8-TEST-PLAN.md`. It includes the M8-03 frame check, which needs a
skip and a pause during talk. (b) has since passed on the re-run above.
M8 is not passed until (c) has run and its README row is filled in.

## 2026-10-08 (evening, 17:26–17:58) — eight people at two feet, music at 66 %: the bucket reads `solo`, and the one `3` came under an instrumental (non-gating)

**Setup.** Informal party playback, not a gate and not run from a run
sheet: the founder had RTR DJ for the room and kept the board running so
the session's data would be kept. JPad (reference machine), `main` @
`14d20f7`; working tree clean apart from the founder's
`data/playlists.json`, which has no content diff against the committed
blob. Config is this machine's `.env` over `config.py` defaults. Headcount
at defaults (`cluster_threshold` 0.70, `min_interval_s` 2.0,
`min_speech_ratio` 0.2, `buffer_s` 90.0, `min_cluster_frac` 0.10,
`smooth_tau_s` 20.0, `hysteresis_k` 3); rescue unset, so the shipped
default (off) applies. `RTR_MUSIC_AWARE_ENABLED=1`, dominance knots
`RTR_MUSIC_DOMINANCE_LO/HI=0.022/0.050` (**PROVISIONAL**, FIELD-NOTES
2026-09-06), `RTR_VAD_PLAYBACK_THRESHOLD=0.75`. Real playlist mapping, DJ
live (provider status `active` at 17:26:28). At launch the advisory anchor
was stale (698 127 s) and ignored; 70 JPad-measured track signatures
loaded. Capture from `Microphone Array on SoundWire D` (pinned in `.env`,
confirmed in the log).

Room: **8 people**, a small room, on average **~2 ft from the laptop**
(founder). **Windows output 66 %, Spotify 100 %** (founder). That is about
double the 32 % small-room operating level and near the 76 % large-room
level (`docs/DOMINANCE-LADDER-RUN-SHEET.md`); neither covers this room.
Output presumed through the laptop's own speakers. **Not recorded:**
Dolby Atmos state, Windows mic input level.

Launch: the founder started the dashboard from Claude Code with the `!`
prefix, so Claude Code captured the log and **killed the process at its
30-minute background limit at 17:58**. The session's end is the harness,
not RTR. Log: `data/sessions/2026-10-08-run2-8people.log`, with
`data/sessions/2026-10-08-conditions.md` beside it (both gitignored,
uncommitted). **No audio was recorded**, so unlike 2026-09-30 this session
cannot be replayed.

**What was captured.** The log records every DJ selection with the cell
(bucket, valence band, arousal band) it was made for: 41 in 32 minutes
(30–45 s apart while the cell held), and 7 pushed into Spotify's queue inside the
boundary window. The corpus took 9 records in the window (6 overrides: 5
`played_through`, 1 `manual`; 3 `good` annotations), each with full
state.

| Cell the selection was made for | Selections |
|---|---|
| `solo` / mid / high | 19 |
| `solo` / high / high | 14 |
| `solo` / mid / mid | 1 |
| `pair` / high / high | 4 |
| `pair` / mid / high | 1 |
| `3` / mid / high | 2 |

Corpus snapshots (headcount internals as stamped):

| Time | Record | Bucket (conf) | Raw clusters | Fragmentation | Dominance | Playing |
|---|---|---|---|---|---|---|
| 17:26:49 | manual | `solo` (0.80) | 3 | 0.20 | 1.0 | *Fight 4 U* — Ookay |
| 17:27:15 | good | `pair` (0.72) | 2 | 0.48 | 0.975 | *Passionfruit* — Drake |
| 17:31:50 | played_through | `solo` (0.65) | 1 | 1.00 | 1.0 | *Passionfruit* — Drake |
| 17:32:18 | good | `solo` (0.64) | 1 | 1.00 | 0.907 | *Billie Jean* — Michael Jackson |
| 17:40:06 | played_through | `solo` (0.06) | 1 | 1.00 | 0.471 | *One Last Time* — Ariana Grande |
| 17:43:06 | played_through | **`3` (0.87)** | 4 | 0.53 | 0.786 | ***The Mic — 12" Instrumental*** — MF DOOM |
| 17:47:22 | good | `solo` (0.63) | 1 | 1.00 | 1.0 | *I Hear Voices Pt. 1* — MF DOOM |
| 17:50:00 | played_through | `solo` (0.66) | 1 | 0.88 | 1.0 | *I Hear Voices Pt. 1* — MF DOOM |
| 17:55:43 | played_through | `solo` (0.57) | 1 | 0.82 | 1.0 | *Heaven Can Wait* — Michael Jackson |

Certified `speech_ratio` across the 9 snapshots: 0.26–0.98, 7 of 9 above
0.67.

**Findings.**

1. **Eight people read as one or two.** 34 of 41 selections were made for
   `solo`, 5 for `pair`, 2 for `3`; nothing above `3` all session. This
   is far beyond the accepted trade ("undercounting beats phantom crowds"
   covers similar voices merging, not eight people collapsing to one).
   The `solo` readings were not flagged as uncertain: confidence
   0.57–0.66 in five of the seven `solo` snapshots (0.80 in one, 0.06
   in the other).
2. **The collapse has the 2026-09-30 signature.** In 6 of the 7 `solo`
   snapshots `raw_clusters` is 1 and fragmentation is 0.82–1.00: certified
   speech scatters into clusters too small to pass `min_cluster_frac`
   and one cluster is left counted. That is the mechanism the 09-30 replay
   found under vocal hip-hop (fragmentation 0.80). The playlist here was
   mostly vocal (Michael Jackson, Drake, vocal MF DOOM). This session
   cannot separate the guests' talk from certified vocals in that
   `speech_ratio`, so it is consistent with the 09-30 mechanism, not
   evidence of it.
3. **The one `3` came under an instrumental.** Both `3` selections
   (17:42:32, 17:43:06) and the only `3` snapshot (conf 0.87, 4 raw
   clusters, fragmentation 0.53) fall while *The Mic — 12" Instrumental
   Version* played (pushed 17:39:50). That is the 09-30 direction: the
   playback gate holds music the VAD only half-believes. One instance, and
   the next instrumental (*Greenbacks — 12" Instrumental*, pushed
   17:42:54) did not hold it: the bucket was `pair` at 17:43:39 and `solo`
   by 17:44:08. The log doesn't say when *Greenbacks* actually started.
4. **Dominance was pinned and says nothing here.** It sat at 1.0 in 5 of 9
   snapshots and ≥ 0.47 in all. At 66 % that is expected, but the
   2026-09-30 offline check found speech alone reaching the provisional
   knots, and eight people at 2 ft is loud speech. This session cannot
   inform the knots; the dominance ladder is still the instrument for
   that.
5. **The DJ was judged good while the sensor was wrong.** The founder
   tapped 3 `good`, let 5 tracks play through and made 1 manual pick
   (Hip-Hop / mid at 17:26:49). No vetoes. So the product read was fine
   for this room, but every one of these 9 records stamps `solo`, `pair`
   or `3` for an 8-person room, and `tuning_report.py` will credit those
   verdicts to the `solo`/`pair` cells.
6. **Mapping gaps (aside).** Four selections found no playlist:
   `Hip-Hop` / low ×3, `Pop` / low ×1. The founder's `playlists.json` has
   no low tier for either.

**Earlier the same day (16:40–17:12): seven people, demo.** Same launch
path, same 30-minute kill. 50 selections: `solo` 45, `pair` 5, nothing
higher. Corpus: 2 `played_through`, 3 `good`, all stamped `solo`/`pair`.
Windows volume was not recorded for that run. Log:
`data/sessions/2026-10-08-run1-7people.log`.

**Caveats.** Non-gating and uncontrolled. Volumes are the founder's
recollection; Atmos and mic input are unknown. Who talked, and how much,
was not measured. The selection log samples the cell only at selection
events, and the 9 corpus snapshots fall where taps and track ends put
them. No audio, so no replay and no thr05-style comparison.

**Open items.**

- **Corpus gating.** The 2026-10-08 override and annotation records (9 in
  this run, 5 in the 16:40 run) carry a bucket known to be wrong for the
  room. Under invariant 9 they would be marked, not removed. Whether to
  exclude them from per-cell rates in `tuning_report.py`, and how to mark
  them, is the founder's call. Nothing was changed.
- **Music-detection gate.** This adds an 8-person point to the 09-30 open
  item: no milestone owns the gate. It is not a before-picture, because
  there is no recording.
- **Next informal session.** Launch from a separate PowerShell window
  (no 30-minute limit) with the log teed to a file, as 09-30 part (f) did;
  record Windows volume, Atmos and mic input at the start; a Sound
  Recorder capture would make the session replayable.
- **Operating levels (decided by the founder, 2026-10-08).** 66 % is now
  the 8-person small-room level, added to the volume steps in
  `docs/DOMINANCE-LADDER-RUN-SHEET.md` beside 32 % and 76 %. It is a
  recorded operating level, not a ladder take.

**Founder direction (2026-10-08).** This session is kept as a test and as
reference data, not a calibration: RTR still has building ahead, and the
run was to show eight people how far it has come. From here on, informal
sessions are assessed on three recorded variables: **room size** (people
and room), **Windows volume %** (Spotify at 100 %), and **the song
decisions** (the DJ's selections and the cells they were made for, plus
the labels). This entry is the first row on that basis.

## 2026-09-30 (late night, offline) — before the dominance ladder: speech alone already reaches the provisional knots

**Setup.** No mic and no session: analysis only, written while preparing
`docs/DOMINANCE-LADDER-RUN-SHEET.md`. New tool:
`scripts/analyze_dominance_wav.py`. It replays the engine's dominance input
on a WAV: 5 s windows every 2 s, streaming Silero at the playback
certification threshold (0.75), the same `dsp.analyze` high-band share and
the same `music.dominance()` ramp. Only windows with speech ratio ≥ 0.2,
the ones the correction acts on, are scored. Config is
`Config.from_env()` on JPad, with knots in force at 0.022 / 0.050
(PROVISIONAL). Input: the five solo speech captures from 2026-09-06
(night). They are speech only, with no music, from the built-in array,
with mic enhancements "as-is" per their sidecars.

| capture | n | p50 | p95 | max | m ≥ 0.25 under 0.022/0.050 |
|---|---|---|---|---|---|
| A centre | 43 | 0.0281 | 0.0392 | 0.0407 | 46.5 % |
| B wall + corner | 43 | 0.0166 | 0.0318 | 0.0386 | 9.3 % |
| E centre, still | 43 | 0.0320 | 0.0419 | 0.0484 | 65.1 % |
| F centre, natural + movement | 43 | 0.0300 | 0.0508 | 0.0615 | 58.1 % |
| G centre, natural, 4 min | 118 | 0.0304 | 0.0492 | 0.0613 | 54.2 % |

**Findings.**

1. **Speech alone reaches the provisional `HI`.** Pooled over 290
   windows: p50 0.0285, p95 0.0457, max 0.0615. The same afternoon's
   ladder controls, read live off the dashboard, maxed at 0.0198 /
   0.0298 / 0.0346. Those were what `LO` 0.022 was fitted against. The
   speech-over-music takes the knots were fitted on read 0.032 (56 %) to
   0.048 (76 %), inside this speech-only range.
2. **Consequence, if it holds.** With music playing, a speech window's own
   high band would put it at m ≥ `pull_m_floor` about half the time.
   Such windows bank pull samples that measure speech, not music, and
   apply corrections where there is no contamination. The 09-06 evening
   session's bimodal m (17 / 51 records at or above `HI`) is consistent
   with this, but doesn't prove it.
3. **Not yet attributable.** The captures and the ladder controls differ
   in level (−31 to −35 dBFS here vs −38.7 live), talking distance and
   style. They also differ by whatever caused the still-open
   morning/evening discrepancy (2026-09-06, finding 5). Corpus records
   can't settle it either: every speech record from September was taken
   with music playing (p50 0.017–0.042, overlapping both).

**What follows.** No knot changed. The run sheet's controls now span
distance (C2) and speaking style (C3), with an ABA repeat (C1 / C4) for
drift. Its pre-registered rule has an explicit outcome **C (not
separable)**. That outcome changes no knots and files the proxy
replacement that 2026-09-06 finding 1 anticipated. Optional Block X tests
the mic-enhancement toggle directly.

## 2026-09-30 (late night) — the Mac is retired; the 07-15 gate WAV replays identically on JPad

**Context.** Founder direction: the 2019 Intel MacBook Pro is dead and will
not be used again. JPad is the only machine (addendum to
`docs/MACHINE-DOCTRINE-REVISION.md`). The Mac's surviving files are on the
founder's "Yale Laptop" network share, mapped on JPad as `Z:`. The
2026-07-15 M7 gate recording was copied from it and hash-checked against
the share copy: `data/captures/m7-gate-2026-07-15.wav`, 16 kHz mono,
24.42 min, 46,890,966 bytes, SHA-256 `8E5E1D6B…C044A9C482`. `AUDIT.md`
was not on the share, nor on JPad or the founder's PC. Its findings
survive only as citations in `ROADMAP.md`.

**Run.** An offline replay; no mic, nobody in the room. JPad, `main` @
`14c205b`:
`.venv\Scripts\python.exe scripts\m7_replay_session.py data\captures\m7-gate-2026-07-15.wav`.
The script is unmodified and mirrors the **Mac's 07-15 session config**,
not JPad's `.env`:
- headcount interval 4.0 s (JPad live runs 2.0);
- certification threshold 0.5;
- min speech ratio 0.2;
- `HeadcountEstimator` / `BucketSmoother` defaults;
- ECAPA on 2 torch threads.

Wall time was 7 m 58 s for both passes. There were two warnings, neither
affecting the result: scipy skipped a non-data WAV chunk (likely the Mac's
`afconvert` metadata), and SpeechBrain reported no torchaudio backend
(audio is read with scipy, not torchaudio).

| | JPad, 2026-09-30 | recorded (Mac, 2026-07-15) |
|---|---|---|
| rescue OFF (shipped default) | solo 126 / pair 110 / `3` 45; 45 / 281 hops above pair | solo 126 / pair 110 / `3` 45 |
| rescue ON | solo 25 / pair 76 / `3` 43 / `4` 50 / `6` 46 / `8` 41; buckets 4/6/8 on **137 / 281** hops | buckets 4/6/8 on 137 / 281 hops |

**Findings.**

1. **The headcount path's output is identical across the machine change, at
   bucket level** (embeddings and distances were not compared). That covers Silero VAD, ECAPA embeddings, average-linkage
   clustering, the min-mass floor and the smoother. A different CPU, OS, BLAS
   and torch wheel build (same pinned versions) produced the identical
   histogram on both settings. The `CLAUDE.md` rule that headcount changes
   must reproduce this histogram can now be checked on JPad, with the Mac
   gone.
2. **It says nothing about capture.** The WAV fixes the input, so this
   result covers inference on JPad. It doesn't cover JPad's mic path, where
   calibration has already been shown not to transfer (2026-09-06 entries).
   It also doesn't cover JPad's live cadence: at 2.0 s the count-based
   hysteresis (`hold_k` 3) flips the bucket in ~6 s, against ~12 s at 4.0 s.
3. **The pins are why this held.** Every version in `pyproject.toml` matched
   the Mac's. With the Mac retired, the pins' original reason is gone, but
   this replay is the before/after check any future pin lift must pass. It
   now has a JPad baseline to compare against.

**Open.** None from this run. Recorded so the next headcount change knows
the 07-15 arbiter runs here and what it costs: about 8 minutes, with models.

## 2026-09-30 (night, ~19:00–20:25) — the part (f) solo collapse replayed: vocal hip-hop passes the playback gate and reads as one voice

**Setup.** This is an offline replay of the afternoon's consent-gated
recording, to answer that entry's open item: did the 15:00–15:13 solo
collapse follow the music or the talk? JPad, `main` @ `84468ff`. The
recording is `data/captures/ReadTheRoom M7 Just Dani and Brandon.m4a`
(uncommitted), made with Windows Sound Recorder on JPad itself while the
dashboard ran. Its input device is inferred to be the default, the
built-in array the dashboard used (`Microphone Array on SoundWire D`);
that is not verified. It is AAC, 48 kHz stereo, 1664.1 s. It was
converted to 16 kHz mono PCM with the built-in `Windows.Media.Transcoding`
API (JPad has no ffmpeg) to `data/captures/m7-partf-2026-09-30-16k.wav`.
**Alignment:** the level drops at offset ~540 s and returns at ~585 s.
That is the 45 s of silence after the 15:09:29.9 accidental Skip, so the
recording starts at **≈15:00:30** (founder's estimate: 15:00:32).

The replay script (`data/partf-replay/replay_partf.py`, local, not
committed; `scripts/m7_replay_session.py` is left as the 07-15 evidence)
drives the real Silero `VadGate` → `speech_segments` → ECAPA →
`HeadcountEstimator` → `BucketSmoother`. It **mirrors this session's JPad
config**, not the Mac's: headcount interval **2.0 s** (not the committed
script's 4.0, ROADMAP M10-05), min speech ratio 0.2, certification
threshold **0.75 while playback is active** (`RTR_VAD_PLAYBACK_THRESHOLD`)
and 0.5 otherwise. `playback_active` comes from the session timeline (off
only in the 45 s Skip gap), and the engine's rolling noise floor
(`Ema` τ 60 s over windows with raw ratio < 0.1) is passed to the
estimator. Rescue off. Two variants: **faithful** (the above) and
**thr05** (0.5 always, i.e. the playback gate removed). Per-hop dumps are in
`data/partf-replay/{faithful,thr05}.jsonl` (830 hops each).

**Correction made during the analysis.** The first run wrote both
variants to one file, and the first read took the tail, which was the
thr05 report, as the faithful one. For a short while that gave a wrong
provisional read ("the replay collapses under jazz too; the music is not
the cause"). Both variants were rerun into separate files. The numbers
below are from those, and the thr05 rerun reproduced the first run
exactly.

| Music playing (wall clock) | Faithful (0.75 gate) | thr05 (no gate) | p ∈ [0.5, 0.75) |
|---|---|---|---|
| *Tick, Tock* — MF DOOM, vocal hip-hop (15:00:30–15:05:34) | solo 117, pair 23, 3: 3 (ratio 0.79, frag 0.80) | solo 118, pair 11, 3: 11, 4: 8 | **8.6 %** |
| *Rhymes Like Dimes* — instrumental hip-hop (–15:07:46) | solo 43, pair 10 (ratio 0.45, frag 0.89) | solo 65 (frag 1.00) | **34 %** |
| *Swanee River* — big band (–15:09:30) | **pair 40**, solo 2 (ratio 0.46) | solo 51 (frag 1.00) | 22 % |
| no music, Skip gap (–15:10:15) | solo 22 | solo 22 | 5 % |
| founder's manual Hip-Hop / mid playlist (–15:14:13) | solo 66, pair 50 (ratio 0.80) | solo 88, pair 30 | 10 % |
| jazz, *Sophisticated Lady* onward (–15:28:14) | pair 152, **3: 108**, 4: 23, solo 59 (ratio 0.55, frag 0.62) | solo 194, pair 182, **no 3** | 16 % |

Occupancy was 3 throughout until 15:26. `crowd_weight` peaked at 0.011.
"frag" is the estimator's `fragmentation`: the fraction of segments in
mass-failing stray clusters.

**Findings.**

1. **The replay reproduces the live collapse from the audio alone.** It is
   mostly `solo` under hip-hop and `pair`/`3` under jazz, and the switch
   is sharp: `solo` at 15:13:30, `pair` at 15:14:00, `3` by 15:14:30.
   That is within 30 s of the hip-hop → jazz change (*Sophisticated Lady*
   started ~15:14:13). The conversation did not have to change for the
   reading to change.
2. **Vocal hip-hop passes the playback gate.** The VAD scores the rap as
   confident speech. Only 8.6 % of its chunks fall in the
   [0.5, 0.75) band that the 0.75 gate removes, against 34 % for the
   instrumental hip-hop track. The certified ratio is 0.79–0.80 under vocal
   hip-hop and 0.55 under jazz, with the same three people talking. So
   the vocals enter the embedding buffer as a voice. Under them,
   fragmentation sits at 0.80: the guests' speech scatters into clusters
   too small to pass `min_cluster_frac`, and one cluster is left counted.
   **Founder confirmation:** the vocals on those tracks were "powerful".
3. **The playback gate is load-bearing.** Without it (thr05), every music
   segment collapses, jazz included: 0 hops at `3`, fragmentation 1.00 on
   the instrumental and big-band tracks. With it, jazz reaches `3` and big
   band holds `pair`. The gate works for music the VAD half-believes and
   fails for music it fully believes.
4. **This contradicts the basis of the M5 deferral on this hardware and
   content.** M5-PROPOSAL Deliverable 3 deferred the ML music-detection
   gate because "the strict `vad_playback_threshold` already rejects sung
   vocals outright": Mac, Pop, silent room, speech_ratio ≤ 0.003. On JPad's
   built-in array at 32 % Windows volume, rap vocals certify. That is the
   proposal's own build trigger (ii), "phantom certification the threshold
   gate can't hold", observed. (09-24 found the related high-volume regime:
   "at listening volume the music is the crowd".)
5. **Energy is exposed too, through the same certification.**
   `energy_score` weights loudness 0.30, onset activity 0.20, certified
   `speech_ratio` 0.25 and arousal 0.25. During playback, the first three
   are computed on room-plus-music audio with no correction (the M6
   correction covers arousal and valence only), and `speech_ratio` carries
   the certified rap. The energy trend feeds the mapper's `energy_action`
   when the arousal trend is flat, so the DJ can partly read its own output.

**Caveats.** This is one session, with one occupancy (3). The recorder's
input device is inferred. Who was talking was not measured. The
music-free stretches (the Skip gap, and a ~40 s gap before the jazz) are
shorter than the 90 s buffer, so they are not clean controls. Both read
`solo` while still holding hip-hop-era embeddings.

**Open items.**

- **No milestone owns the music-detection gate.** It was deferred at M4,
  deferred again at M5 with reopen triggers, and kept deferred at M6, which
  built emotion-only signature correction. ROADMAP M8–M11 has no item for
  it. This evidence meets an M5 reopen trigger; it needs a charter.
  Sequencing: it changes the engine's certification point, so it waits
  for M8-01/M8-02 (engine soft freeze), and it is REQUIRES-REVIEW
  (published sensor semantics).
- The replay data in `data/partf-replay/` is the before-picture for any
  such gate: rerun the same recording through it and compare the table
  above.

## 2026-09-30 (evening, 18:09–18:50) — the Spotify 204-but-silent probe: the desktop client drops bare-uris plays; playlist context plays

**Setup.** Follow-up to finding 6 and 7 of the afternoon's part (f) entry
(below). JPad (reference machine), `main` @ `5a689ec`, investigation
branch `playback-context-play`. The dashboard was **not** running. The
probe was a scratch script (uncommitted) driving the real
`SpotifyProvider` transport against device `JPAD`
(`14457cb3376e2331de66eddffb17cc42ebc9401d`). It sent one control call per
case, then polled `GET /me/player` every 0.5 s for 10 s. The founder was
present with the Spotify desktop app open, music through the laptop
speakers, and reported what was audible. Tracks:
*RUSH* (`29jN3FY0OcxtKOQCjZD8rQ`, Jazz / mid) and *Can You Feel It - 7"
Version* (`4qv7YSyt5UV8LvrXyE8sGn`, Pop / high), the two tracks whose plays
went silent in the afternoon session.

| Time | Starting state | Request | Trace | Heard |
|---|---|---|---|---|
| 18:09:32 | idle: no active session, JPAD `is_active=False` | `PUT /me/player/play` `{"uris":[RUSH]}` | 204, then no session for 10 s | nothing |
| 18:09:51 | idle | `PUT /me/player` `{"device_ids":[JPAD],"play":true}`, then the same play | 204 + 204, then no session for 13 s | nothing |
| 18:32:32 | playing (*Welcome To New York*, started by hand) | bare `uris` (*Can You Feel It*) | 204. Current track still read as playing at +0.25 s; by +0.84 s `item=None`, `progress=0`, `is_playing=False`, to +10 s | silence; app controls grayed out |
| 18:32:58 | stuck (`item=None`) | `{"context_uri": <Jazz/mid playlist>, "offset": {"uri": RUSH}}` | `is_playing=True` at +1.2 s, progress advancing | *Rush* |
| 18:41:27 | paused by hand (*April in Paris*, playlist context) | bare `uris` (*Can You Feel It*) | 204, `item=None` by +0.95 s | silence |
| 18:41:46 | stuck (`item=None`) | context + offset (RUSH) | `is_playing=True` at +0.6 s | *Rush* |
| ~18:48 | paused (*Rush*) | real `SpotifyProvider.play` after the fix (*Song For My Father*, configured as an `open.spotify.com` URL) | `is_playing=True` at +0.5 s, same id reported | *Song For My Father* |

**Findings.**

1. **The Windows desktop client drops bare-`uris` plays.** It answers
   204, unloads whatever was loaded, and loads nothing. That is 4 of 4:
   the two in-session plays (15:09 from a playing track, 15:30 from a
   hand-paused one) and the two probes (18:32 playing, 18:41 paused). The
   grayed-out app controls the founder saw during the session are this
   `item=None` state. There was nothing loaded for Play to resume, which
   is why the 15:09 recovery needed a playlist picked by hand.
2. **Context + offset plays**, 2 of 2 from the stuck state (0.6 s and
   1.2 s), plus 1 of 1 through the fixed provider (0.5 s). The seven
   `POST /me/player/queue` pushes in the session all played, so the
   client's queue path is unaffected.
3. **An idle device with no active session drops every command**,
   including transfer (`PUT /me/player` with `play: true`), 2 of 2. No
   request format recovers it; only a human pressing Play in the app did.
   The controller can only notice it and degrade honestly.
4. **It is not the tracks.** Both are `is_playable=True` in the account's
   market, with no Web-API relinking (`linked_from` absent). The same
   holds for all seven queued tracks that played. But the client did
   report a **different id** for RUSH when it played it (`2PXnV9PBUGW4v5u6WJpCjG`,
   titled "Rush"), and not for *Song For My Father*. The substitution is
   the client's own, invisible to the Web API.
5. **It is a client-side change between 09-06 and 09-30.** On 09-06 the
   same code, device and call made nine direct plays (5 skips, 4 manual
   picks) with no silence reported. For example, the 22:49:12 skip started
   *Thunderstruck*, whose own skip 2 s later started *Hot Blooded*. An
   unrelated project filed the same Windows-desktop symptom the same day
   (Parachord issue #985, opened 2026-09-30: `play` 204 to a Windows
   desktop device that has not become active).
6. **Playlist continuation is the right mode (founder).** After the
   context play, *Rush* ran out and Spotify carried on to *April in Paris*
   with nothing queued. The founder judged continuing through the cell's
   playlist, rather than silence, to be correct. Continuation tracks are
   not controller picks and cannot earn a `played_through`: emission
   requires an attributed id.

**Change** (branch `playback-context-play`, founder-approved):
`SpotifyProvider.play` sends `context_uri` (the track's configured
playlist, normalized) plus `offset.uri`, and falls back to bare `uris`
only for a track with no playlist. The controller now verifies every play
at the first state poll at least `RTR_PLAYBACK_START_VERIFY_S` = 3.0 s
after it. A start fails if nothing is playing, or if the track the play
was meant to interrupt is still playing. A failed start raises
`ProviderError`, which degrades to shadow for a poll, logs a warning, and
waits for the next emission with no retry. The 3.0 s default is ~2.5× the
slowest measured start (1.2 s); a poll 0.25 s after the call still showed
the old track, so an early verdict proves nothing. The verdict does not
demand the requested id (finding 4); a substituted id is logged at INFO.
308 tests pass.

**Open items.**

- **Attribution misses substituted ids.** `played_through` and queue
  take-over match the requested id, so a track the client plays under
  another id can never earn a weak positive. It is visible now as an INFO
  line; it needs a design (e.g. match on playlist position or on
  title/artist/duration).
- **Idle no-session state.** Verification will surface it as repeated
  degraded blips, one per emission. The dashboard could say "press Play
  in Spotify once" instead.
- **Live re-check in the next session:** one Skip, one "Wrong vibe" and
  one bootstrap after a hand pause, with no silence expected and no
  `nothing started` warnings.

## 2026-09-30 (afternoon, 14:58–15:31) — M7 part (f) live DJ sweep: three people, not five; rung `3` drives cells, but only after a 13-minute solo collapse at arm's length

**Setup.** Run under `docs/M7-PART-F-RUN-SHEET.md`, on JPad (reference
machine), branch `milestone-7-stable-middle` @ `a1e2d6b` (local, 7 commits
ahead of `origin`; nothing pushed or committed in-session). The working tree
was clean apart from the founder's `data/playlists.json`, which is
byte-identical to the committed blob on both `main` and the branch (only the
stat info was stale), so the checkout carried it across untouched. Config is
this machine's `.env` over the branch's `config.py` defaults. Headcount is at
defaults, verified value-by-value against the branch's `src/sensing/config.py`
(`cluster_threshold` 0.70, `min_interval_s` 2.0, `min_speech_ratio` 0.2,
`buffer_s` 90.0, `min_cluster_frac` 0.10, `smooth_tau_s` 20.0,
`hysteresis_k` 3). Rescue is unset in `.env`, so the shipped default applies
(`enabled=False`, margin 0.80). Other values that matter:
`RTR_MUSIC_AWARE_ENABLED=1`, dominance knots
`RTR_MUSIC_DOMINANCE_LO/HI=0.022/0.050` (**PROVISIONAL**, FIELD-NOTES
2026-09-06), `RTR_MUSIC_MAX_CORRECTION=0.6`,
`RTR_VAD_PLAYBACK_THRESHOLD=0.75`, `RTR_NOISE_FLOOR_TAU_S=60.0`,
`RTR_PLAYBACK_ADVISORY_DB_OVER_FLOOR=10.0`. Real playlist mapping
(`data/playlists.json`, not the inert file part (c) used).

Preflight (§B, Claude): pytest **291 passed** on the branch. A read-only
Spotify check refreshed the token and found `JPAD` visible and active, and
all 11 mapped cells resolved (19–100 tracks each). `tuning_report.py` exited
0 on the pre-session corpus.

Room: mic input 34 %. **Windows output 32 %** (the 09-24 carry-over was
75 %; the founder kept 32 % deliberately for the whole session). Spotify
100 %. Capture from `Microphone Array on SoundWire D` (built-in). Output
through the laptop's own speakers (founder). The laptop sat **within arm's length
of everyone** (founder). The dashboard ran with its log teed to
`data/m7-partf-2026-09-30.log` (uncommitted). At launch the saved advisory
anchor was stale (2 055 351 s) and was ignored, and 54 JPad-measured track
signatures loaded.

Consent-gated external audio recording from ~15:00:32 (both guests
agreed): `data/captures/ReadTheRoom M7 Just Dani and Brandon.m4a`
(uncommitted, gitignored). It is AAC, 48 kHz, 2 ch, 1664.1 s (27.7 min),
so its nominal end is ~15:28:16. It needs converting to 16 kHz mono WAV
before `m7_replay_session.py` can read it, and JPad has no ffmpeg.
Alignment has a built-in mark: the Skip at 15:09:29.9 and the ~45 s of
silence after it. `capture_room_wav.py` was not used on the branch.

**Ground truth** (called out live by the founder, logged against the wall
clock):

| Time (EDT) | Event | Occupancy |
|---|---|---|
| ~14:55 | Guest 1 in the room with the founder | 2 |
| 14:58:20 | Dashboard up; provider active | 2 |
| ~15:00:32 | Guest 2 arrives | 3 |
| 15:09:29 | Founder hits **Skip by accident** on the dashboard; music stops | 3 |
| ~15:10:15 | Founder restarts playback by hand in Spotify: the **Hip-Hop / mid playlist** (not a controller pick) | 3 |
| 15:26 | Guest leaves | 2 |
| 15:27 | Guest leaves; founder alone | 1 |
| ≤15:30:43 | Founder pauses Spotify | 1 |
| 15:30:43 | Controller sees nothing playing and sends a bootstrap `play` (`RUSH`): Spotify returns 204, but **no music plays** (founder) | 1 |
| ~15:31:00 | Founder says a few sentences ~30 s after pausing, then Ctrl-C (anchor written 15:31:00.5, log ends 15:30:58) | 1 |

Five were invited and three attended. Peak occupancy was 3, for about
25.5 min (15:00:32–15:26).

### Checkpoints (§E)

**1. New buckets drive cells — PASS as written; rung `6` unobservable.**
There were 40 selections from the log (`for cell (…)`). Split by ground truth:

| Truth | solo | pair | 3 | 4 |
|---|---|---|---|---|
| 1 (after 15:27) | – | 1 | 2 | – |
| 2 | 1 | 3 | 1 | – |
| 3 | **13** | **14** | **4** | 1 |

With 3 present, `('3', …)` drove the cell 4 times (15:15:44, 15:19:58,
15:22:37, 15:24:36). The criterion reads "at least one `('3', …)`, and if
occupancy reached 5–6, `('6', …)`". Occupancy never passed 3, so rung 6 had
no chance. Excluded as evidence: the 14:59:28 `('3', …)` with 2 present (one
rung over) and the two post-departure `('3', …)` picks (15:27:14, 15:29:09),
where silence holding the last reading is by design (invariant 5). One
`('4', …)` at 15:24:06 with 3 present. `4` is an existing ladder rung seeded
from `_SMALL_2020`, so the label is valid but the count is one over.

**2. Presence, gating and advisory — PASS on what was exercised.** 4 of 4
`played_through` records were `occupied=True`, `basis=fresh`
(staleness 1.6–2.0 s), and every one had at least one person present. No
completion happened in an empty room, so the `absent` path **was not
exercised** (09-06 baseline: 38 fresh / 1 handoff / 4 absent).
`envelope_advisory` was False on all 12 corpus records.

**3. No crowd-regime excursions — PASS.** `headcount_crowd_weight` was 0 on
11 of 12 records and **0.004** on one (15:18:19 annotation, 3 present,
raw_clusters 3). That is ≈ 0 per the criterion, but it is the first non-zero
value against the 09-06 baseline of exactly 0 on all 59 records.
`rescued_clusters` was 0 throughout.

**4. Tuning report reads the session back — PASS.** Exit 0, no errors, and
the day's 7 annotations and 5 overrides were read (annotation records
374 → 381; overrides 150 → 155). Rung-3 rows appear in the per-cell
breakdown, and `3 / mid / mid` rose 15 → 17 good from this session.
Caveat: rung `3`/`4`/`6` rows were already present from earlier sessions, so
"appears" was true before today. The session's own contribution is the
+2 on `3 / mid / mid`.

### Findings

1. **A 13-minute solo collapse at close range.** From guest 2's arrival to
   15:13:09 there were 15 picks with 3 present: **12 `solo`, 3 `pair`**.
   Every corpus record in that window has `raw_clusters=1` and smoothed
   log2 0.00–0.24 (e.g. the 15:09:29 skip: `solo` at 0.77 confidence,
   recent raw log2 `[1,0,0,0,0]`, fragmentation 0.906). The laptop was at
   arm's length, so the 2026-08-09 far-field explanation does not cover
   this.
2. **Then the middle resolves.** From 15:13:40 to 15:26 there were 17 picks:
   **11 `pair`, 4 `3`, 1 `4`, 1 `solo`**. Records show `raw_clusters` 2–4
   and smoothed log2 1.16–2.04.
3. **What changed at ~15:13 is unmeasured.** The music changed at about
   the same time. Until ~15:14 it was hip-hop: controller-picked MF DOOM
   (vocal and instrumental), then from ~15:10:15 the founder's manual
   Hip-Hop / mid playlist. From ~15:14:13 the controller's pushed jazz
   played (*Sophisticated Lady*, pushed 15:13:56; its `played_through`
   landed at 15:16:37 with a 144 s duration). `emotion_music_dominance` on the early records ranged
   0–1.0 and on the later ones 0–0.125. So did the conversation, which
   warmed up. The two are confounded. The recording, if it is 16 kHz mono,
   can separate them offline with `m7_replay_session.py`. No knob moved.
4. **One phantom voice at 15:23:50.** With 3 present: `raw_clusters=4`,
   smoothed log2 2.04, bucket `4` at confidence 0.83, music dominance 0.
   This is the "over" direction the project guards against. It happened once
   and did not persist.
5. **The accidental Skip is in the rates.** The override (line 3 of
   `data/overrides/2026-09-30.jsonl`, ts 1790795369.906, vetoing *Swanee
   River* at 103 s) was written before the action (invariant 8 held). The
   tuning report counts it: skips 12 → 13, `solo / high / mid` gains a skip,
   and §7 goes from `arousal_high` 3 → 4 vetoes within 0.10. The corpus has
   no way to retract an accidental label, and the corpus is never edited.
6. **Skip stopped the music, and the log does not show why.** The controller
   sent `PUT /me/player/play` for the held next-up at 15:09:30.035, and
   Spotify returned **204**. No pause was sent. The founder heard silence
   and ~45 s later restarted playback by hand from the Hip-Hop / mid
   playlist in Spotify. That track was not a controller pick, and no
   `played_through` was written for it (the next is 15:16:37, a controller
   push), which matches the rule that an external track is not a
   positive.
7. **The same 204-but-silent after the end-of-session pause.** The
   founder paused Spotify. At 15:30:43 the controller, seeing nothing
   playing, issued a bootstrap `play` (`RUSH`, cell `('pair','mid','mid')`).
   Bootstrap fires only when `now is None or not now.is_playing`
   (`src/playback/controller.py:269`), so the pause came first. Spotify
   returned **204**, and no music played (founder). The anchor write at
   15:31:00.5 agrees: it persists only while `playback_active` is not True
   (`src/dashboard/bridge.py:76–79`). This is finding 6's behaviour a
   second time: Spotify accepted a `play` and stayed silent, once from a
   playing track (15:09) and once from a hand-paused one (15:30). See the
   evening probe entry above. Separately, **by design a Spotify
   pause does not stop the controller**: an emission during the pause
   tries to bootstrap the music back. Here the attempt failed silently.
   The anchor was saved at **−50.7 dBFS**, against the 09-24 quiet anchors
   of −59.5 and −55.8. The pause-to-stop gap was ~30 s plus a few
   sentences (founder), short of the minute M11-02 asks for, so with a
   τ = 60 s floor the saved value is probably partly music-inflated. It is
   handed to any session that starts before ~03:31 on 2026-10-01 (12 h max
   age). The file was left untouched.
8. **Playlist mapping gaps** showed up as `no mapped playlist` for Pop/low,
   Hip-Hop/low and Jazz/high. These are coverage gaps in the founder's
   mapping, not faults. Zero errors in the dashboard log for the whole
   session.

### Open items

- **Gate decision (founder, 2026-09-30): part (f) closes on this
  evidence.** Checkpoint 1 passes as written with 3 occupants. Rung 6 was
  not exercised and is carried as an open observation, not a gate
  condition. This closes the last open part of M7. Merged into `main` the
  same day (`4e321b1`, local, not pushed) after founder sign-off on the
  docs-conflict resolution.
- Convert the recording to 16 kHz mono and replay it through `m7_replay_session.py` to
  test whether the 15:00–15:13 collapse follows the music or the talk.
- The corpus needs a way to retract an accidental human override without
  deleting it (additive schema: an append-only retraction record, excluded
  by `tuning_report.py`). This is a design item, not an ad-hoc fix.
- Diagnose why Spotify returned 204 to `PUT /me/player/play` and stayed
  silent, twice (findings 6 and 7). Diagnosed the same evening (entry above).
- Pausing in Spotify is not a stop: by design the controller tries to
  bootstrap back into play (it failed silently here). The M11-02 "wait a
  minute after pausing" protocol needs a pause the controller respects, or
  a different stop procedure.

## 2026-09-24 (afternoon, 16:29–17:57) — XVF3800 vs built-in array under playback: the built-in stays the default; at listening volume the music is the crowd

**Setup.** Solo founder, one quiet room, one sitting, continuous animated
speech in the 09-23 style — Block 1 of
`docs/XVF3800-PLAYBACK-RUN-SHEET.md` (Block 2, echo cancellation with a
reference, **not run**). JPad (reference machine), branch `main` @
`6bcd083`; working tree clean apart from the founder's uncommitted
`data/playlists.json` curation, unused here. Config is this machine's
`.env` over `config.py` defaults; the values that matter for this
session: `RTR_MUSIC_AWARE_ENABLED=1`, dominance knots
`RTR_MUSIC_DOMINANCE_LO/HI=0.022/0.050` (**PROVISIONAL**, fitted on the
built-in array — FIELD-NOTES 2026-09-06), `RTR_MUSIC_MAX_CORRECTION=0.6`,
`RTR_VAD_PLAYBACK_THRESHOLD=0.75`, `RTR_NOISE_FLOOR_TAU_S=60.0`,
`RTR_PLAYBACK_ADVISORY_DB_OVER_FLOOR=10.0`, headcount at defaults
(`cluster_threshold` 0.70, `min_interval_s` 2.0, `buffer_s` 90.0,
`smooth_tau_s` 20.0, `hysteresis_k` 3). **Non-gating.**

Session-only environment, per leg (`$L` = leg letter), exactly as run
sheet §D: `RTR_PLAYBACK_ENABLED=1`,
`RTR_PLAYBACK_PLAYLISTS_PATH=data/playlists-inert.json` (DJ inert — the
controller never touched playback),
`RTR_MUSIC_SIGNATURES_PATH=data/playback-compare/signatures-$L.json`,
`RTR_PLAYBACK_ADVISORY_ANCHOR_PATH=data/playback-compare/anchor-$L.json`,
`RTR_DASHBOARD_ANNOTATIONS_DIR` / `_OVERRIDES_DIR` →
`data/playback-compare/{annotations,overrides}-$L`. Every leg started from
fresh signature and anchor files, so M6 began at zero refs on both mics.
`data/track_signatures-lenovo.json` and `data/advisory_anchor.json` were
checked unchanged (09-06 mtimes) after every leg. No labels tapped.

Track: *Come Fly With Me — Remastered 1998*,
`spotify:track:4hHbeIIKO5Y5uLyIEbY9Gn`, repeat-one on every leg (one
track seen per leg, so it held). Founder note: the intro and outro carry
~15 s of vocal-free instrumental per pass, so each leg's P1 meets them
at a different offset. Music out of the laptop's own speakers
(`Speakers (Cirrus Logic XU …)`, the Windows default output), Spotify
100 %. No SPL readings (Block 2 only). Device indices this boot: built-in
MME `1`, XVF3800 WDM-KS `21` (same as 09-23). XVF3800 in the operating
state via `scripts/xvf3800_dashboard.py` — "AGC frozen at gain 2.0",
verified by `--check` in preflight and by the launcher at each XVF leg.

The founder launched each dashboard and did the talking. Claude ran the
§B preflight (pytest 289 passed; `--check`; device list; Spotify token
refresh + `JPAD` visible; isolation dir absent), verified each launch
(process command line, port 8000, the leg's anchor file appearing under
`data/playback-compare/`, a live frame), ran `leg_snapshot.py --follow`
(the phase clock) and relayed its cues. Frames saved to
`data/playback-compare/leg{A,X,B,X2,B2}.jsonl`, uncommitted by design.

| Leg | Clock | Mic | Windows vol | XVF3800 position | Deviation | Role |
|---|---|---|---|---|---|---|
| A | 16:29–16:42 | built-in MME `1`, stock | **16 %** | ~0.6 m from laptop | volume not at the sheet's 75 % | extra evidence |
| X | 16:46–16:59 | XVF3800 WDM-KS `21`, AGC frozen at gain 2.0 | 76 → 75 % during P0 (no music playing) | ~0.6 m from laptop | music started **P1+85 s**; founder kept talking ~1 min past DONE | extra evidence |
| B | 17:09–17:22 | built-in MME `1`, stock | 75 % | **beside the laptop** (moved before B's clock) | music ~5 s before P1 (end of P0) | verdict: **A** role |
| X2 | 17:26–17:39 | XVF3800 WDM-KS `21`, AGC frozen at gain 2.0 | 75 % | beside the laptop | none | verdict: **X** role |
| B2 | 17:44–17:57 | built-in MME `1`, stock | 75 % | beside the laptop | none | verdict: **A2** role |

Why five legs. Leg A ran at 16 % Windows volume (music at −46 dBFS on the
mic against 09-06's −31.1 at 75 %), and during X the array was found
~0.6 m from the laptop instead of beside it (§A.3), so neither A nor X is
a fair side of the comparison. Rather than amend §G mid-session, the
founder chose to re-run the triple as B, X2, B2 with the rule applied
verbatim (B, X2, B2 in the A, X, A2 roles). A and X stay as evidence
below. For B, X2 and B2 the array sat inches from the laptop, so both
mics shared the NEAR/FAR marks (~0.6 m / ~3 m) exactly (founder, after
the session). The marks did not move between legs. On A and X the array was
~0.6 m off to the side, so the marks were shared only approximately.

**Per-leg, per-phase measurements** (run sheet §F; settled frames = each
phase minus its first 20 s; P1 80 frames, P2/P3 110). "Beyond ±0.25"
counts frames at or past a mapping cutoff, which is the "cutoff crossings" of
the 09-23 entry.

*P0: quiet pre-roll, no music*

| | A | X | B | X2 | B2 |
|---|---|---|---|---|---|
| Loudness p50 · floor (dBFS) | −59.3 · −59.7 | −52.3 · −53.4 | −58.6 · −54.8 | −51.8 · −50.2 | −61.4 · −59.2 |

*P1: music only, silent*

| | A | X (all / music-on only) | B | X2 | B2 |
|---|---|---|---|---|---|
| Loudness p50 · floor · over floor (dB) | −46.1 · −46.4 · 0.3 | −18.0 · −24.9 · 6.9 / −16.5 | −25.5 · −27.6 · 2.1 | **−8.4** · −12.9 · 4.5 | −25.4 · −27.6 · 2.2 |
| Fresh inferences, emotion / headcount | 1 / 1 | 5 / 4 / 4 / 3 in 1.2 min | 15 / 17 | **24 / 25** | 12 / 11 |
| Speech ratio median · p95 | 0.00 · 0.05 | 0.00 · 0.55 | 0.11 · 0.39 | **0.29** · 0.61 | 0.11 · 0.41 |
| Frames ≤ 0.1 (bankable) | 78 / 80 | 64 / 80 / 27 / 37 | 40 / 80 | **18 / 80** | 40 / 80 |
| `envelope_advisory` | 53 / 80 | 11 / 80 | 13 / 80 | **0 / 80** | 12 / 80 |
| Music dominance p5 / p50 / p95 | 0.000 / 0.285 / 1.000 | 0.856 / 1.000 / 1.000 | 0.000 / 0.688 / 1.000 | 0.610 / 1.000 / 1.000 | 0.000 / 0.696 / 1.000 |
| Correction applied · median \|ΔV\| · \|ΔA\| | 58/80 · 0.015 · 0.115 | 39/80 · 0.129 · **0.600** | 67/80 · 0.117 · 0.196 | 77/80 · 0.061 · **0.600** | 70/80 · 0.127 · 0.345 |
| Valence stdev · beyond ±0.25 | 0.026 · 0 | 0.128 · 3 | 0.227 · 32 | 0.202 · 37 | 0.243 · 33 |
| Arousal stdev · beyond ±0.25 | 0.213 · 53 | 0.194 · 30 | 0.131 · 69 | 0.225 · 12 | 0.155 · 36 |
| Buckets · final | solo 80 · solo | None 32, solo 48 · solo | solo 80 · solo | **4 31**, solo 34, pair 15 · **4** | solo 76, None 4 · solo |
| `raw_clusters` | 1: 80 | 1: 48 | 1: 73, 2: 7 | 1: 15, 2: 26, 3: 6, **4: 33** | 1: 52, 2: 24 |

*P2: talking at NEAR, music playing*

| | A | X | B | X2 | B2 |
|---|---|---|---|---|---|
| Loudness p50 · floor · over floor (dB) | −34.9 · −46.4 · **11.5** | −14.8 · −24.9 · 10.1 | −24.1 · −24.3 · 0.2 | −8.2 · −6.1 · **−2.1** | −24.4 · −23.8 · −0.6 |
| Fresh inferences, emotion / headcount | 59 / 60 | 60 / 59 | 52 / 52 | 54 / 55 | 40 / 44 |
| Speech ratio median · p95 | 0.85 · 0.90 | 0.80 · 0.94 | 0.75 · 0.90 | 0.59 · 0.94 | 0.46 · 0.79 |
| Music dominance p5 / p50 / p95 | 0.178 / 1.000 / 1.000 | 0.633 / 1.000 / 1.000 | 0.109 / 0.780 / 1.000 | 0.487 / 1.000 / 1.000 | 0.000 / 0.663 / 1.000 |
| Correction applied · \|ΔV\| · \|ΔA\| | 108/110 · 0.124 · 0.264 | 110/110 · 0.164 · **0.600** | 108/110 · 0.492 · 0.101 | 110/110 · 0.181 · **0.600** | 101/110 · 0.041 · 0.088 |
| Valence p50 · stdev · beyond | +0.133 · 0.202 · 37 | +0.086 · 0.130 · 11 | +0.690 · 0.134 · 110 | +0.486 · 0.149 · 107 | +0.210 · 0.114 · 39 |
| Arousal p50 · stdev · beyond | −0.046 · 0.075 · 0 | −0.101 · 0.069 · 3 | +0.604 · 0.084 · 110 | +0.150 · 0.058 · 3 | +0.516 · 0.133 · 104 |
| Buckets · final | **4 77**, pair 32, solo 1 · **4** | pair 62, 4 42, solo 6 · solo | pair 71, solo 31, 4 8 · solo | pair 84, solo 25, 4 1 · pair | pair 57, solo 37, 4 16 · pair |
| `crowd_weight` p50 · max | **0.35 · 0.77** | 0.00 · 0.16 | 0.00 · 0.01 | 0.00 · 0.11 | 0.00 · 0.04 |
| `raw_clusters` | 1: 108, 2: 2 | 1: 48, 2: 34, 3: 20, 4–6: 8 | 1: 62, 2: 36, 3: 10, 4: 2 | 1: 47, 2: 48, 3: 15 | 1: 46, 2: 16, 3: 26, 4: 18, 5–6: 4 |

*P3: talking at FAR, music playing*

| | A | X | B | X2 | B2 |
|---|---|---|---|---|---|
| Loudness p50 · floor · over floor (dB) | −37.8 · −46.4 · 8.6 | −14.8 · −15.0 · 0.2 | −24.9 · −24.6 · −0.3 | −8.0 · −6.9 · −1.1 | −25.0 · −25.3 · 0.3 |
| Fresh inferences, emotion / headcount | 59 / 60 | 56 / 56 | 43 / 45 | 47 / 50 | 42 / 45 |
| Speech ratio median · p95 | 0.82 · 0.89 | 0.81 · 0.93 | 0.51 · 0.84 | 0.50 · 0.76 | 0.50 · 0.78 |
| Music dominance p5 / p50 / p95 | 0.000 / 0.568 / 1.000 | 0.300 / 1.000 / 1.000 | 0.000 / 0.651 / 1.000 | 0.667 / 1.000 / 1.000 | 0.044 / 0.794 / 1.000 |
| Correction applied · \|ΔV\| · \|ΔA\| | 101/110 · 0.129 · 0.125 | 108/110 · 0.124 · **0.600** | 101/110 · 0.325 · 0.035 | 110/110 · 0.157 · **0.600** | 106/110 · 0.043 · 0.057 |
| Valence stdev · beyond | 0.103 · 0 | 0.102 · 4 | 0.228 · 91 | 0.165 · 103 | 0.211 · 41 |
| Arousal stdev · beyond | 0.103 · 13 | 0.250 · 18 | 0.085 · 110 | 0.069 · 0 | 0.102 · 109 |
| Buckets · final | pair 78, 4 32 · pair | solo 63, pair 24, 4 23 · solo | pair 52, solo 44, 4 14 · pair | pair 81, 4 21, solo 8 · **4** | solo 71, 4 24, pair 15 · **4** |
| `crowd_weight` p50 · max | 0.12 · 0.32 | 0.00 · 0.22 | 0.00 · 0.00 | 0.00 · 0.00 | 0.00 · 0.05 |
| `raw_clusters` | 1: 45, 2: 51, 3: 12, 4: 2 | 1: 94, 2: 16 | 1: 35, 2: 50, 3: 6, 4: 19 | 1: 21, 2: 33, 3: 52, 4: 4 | 1: 65, 2: 15, 3: 10, 4: 14, 5: 6 |

**Signature files** (one track each). "At DONE" is the record; X and B2
kept banking after their followers stopped (talking past DONE on X;
music left playing on B2), so their final files differ.

| Leg | At DONE: V / A · refs · pull V / A · pull_refs | Final file |
|---|---|---|
| A | −0.080 / +0.168 · 45 · +0.127 / −0.050 · 68 | refs 47, pull_refs 68 |
| X | +0.057 / +0.557 · 19 · +0.115 / −0.109 · 13 | refs 24, pull_refs 31 |
| B | +0.033 / +0.467 · 44 · −0.194 / +0.018 · 86 | refs 44, pull_refs 88 |
| X2 | −0.061 / +0.758 · 29 · 0.000 / 0.000 · **0** | refs 34, pull_refs 0 |
| B2 | +0.017 / +0.467 · 53 · +0.107 / −0.035 · 70 | refs 66, pull_refs 82 |

Every file is v3 and stamped with its own capture device. The isolation
kept the stamps honest. Nothing in the store enforced it (finding 8).

**§G verdict, worked through.** Every comparison is X2 vs B. A difference
counts only if it exceeds |B − B2| on the same measure; otherwise it is a
tie.

| Question | Measure | B | X2 | B2 | Band \|B−B2\| | \|X2−B\| | Result |
|---|---|---|---|---|---|---|---|
| 1. Contamination (P1) | fresh inferences, emotion + headcount (fewer better) | 32 | 49 | 23 | 9 | 17 | **built-in** |
| | frames ≤ 0.1 (more better) | 40 | 18 | 40 | 0 | 22 | **built-in** |
| 2. Near talk (P2) | arousal stdev | 0.084 | 0.058 | 0.133 | 0.049 | 0.026 | tie |
| | total beyond ±0.25, V + A | 220 | 110 | 143 | 77 | 110 | **built-in** |
| | solo frames, then final bucket | 31, solo | 25, pair | 37, pair | 6 | 6, not > 6 | tie (final bucket differs inside the band too: B2 ended pair) |
| 3. Far talk (P3) | arousal stdev | 0.085 | 0.069 | 0.102 | 0.017 | 0.016 | tie |
| | total beyond ±0.25, V + A | 201 | 103 | 150 | 51 | 98 | **built-in** |
| | solo frames | 44 | 8 | 71 | 27 | 36 | **built-in** |

The built-in wins all three questions, and the XVF3800 wins none. The
array needed two of three **and** not to lose Q2's solo measure (it
tied that measure, which is moot). **The built-in array stays the everyday
default.** The outcome does not depend on the choice of B over B2 as the
reference: against B2 the array still loses Q1 on both measures (49 vs
23; 18 vs 40) and Q3's solo measure (8 vs 71).

**Findings.**

1. **At listening volume, music drives the *real-count* path, not the
   crowd path.** At 75 %, `crowd_weight` never exceeded 0.05 on B or B2
   and 0.11 on X2, in any phase. Every bucket above `solo` came from
   `raw_clusters` ≥ 2. On the array, music alone did it: X2's silent P1
   reached `raw_clusters` 4 on 33 of 80 frames and **ended in bucket
   `4` with nobody talking**. The built-in's P1 never got past 2 clusters
   and stayed `solo`. The sung vocals are what the array certifies:
   P1 speech median 0.29 on X2 against 0.11 on the built-in, and the
   founder confirmed that X's 0.72 at the end of P1 was the song's
   vocals, not early talking. The 2026-09-06 (night) entry separated
   crowd-path inflation from a genuine `raw_clusters` split. This is the
   split kind, with the music's ECAPA embeddings clustering as voices.

2. **At low volume, one near talker reads as a crowd through the
   floor-relative ramp.** Leg A (16 %, music −46 dBFS) is the opposite
   case to finding 1. `raw_clusters` was 1 on 108 of 110 P2 frames, yet
   `crowd_weight` reached 0.77 (p50 0.35), and the bucket sat at `4` for
   77 frames. The mechanism: continuous talking gives the floor no
   quiescent window (`raw_ratio < 0.1`, `engine.py`), so the floor stays
   frozen at the music's level (−46.4). The talker then sits 11.5 dB
   over it, at the top of the playback-on `loud_term = ramp(over_floor,
   3, 12)` (`headcount.py:446-451`), whose comment reads that ramp as "a
   packed talking crowd sits 10+ dB above it". A single close talker
   over quiet music sits there too. This is the playback-on analogue of the
   09-23 finding 2 (level is a calibration input to the crowd path).
   Filed; the ramp endpoints are not touched here.

3. **The noise floor tracks the music, by design, and at 75 % that keeps
   the crowd path dormant.** The engine feeds the floor "whatever the room
   sounds like when nobody is talking", music included. On B/B2 over-floor
   sat at about 0 dB (−0.6 to +2.2) in every playback phase, which is
   what zeroed `crowd_weight` in finding 1. That's working as
   intended. On X2 the floor rose *above* the median loudness (P2 floor
   −6.1 vs p50 −8.2), since the array's music-only windows between
   phrases outweigh the talk. Recorded, not a defect claim.

4. **§5 Q4: the PROVISIONAL dominance knots do not transfer to the
   array.** On X and X2, music dominance was p50 1.000 in every
   playback phase (p5 0.30–0.86). The median arousal correction was
   **0.600 in every playback phase of both legs**, which is exactly
   `RTR_MUSIC_MAX_CORRECTION`, so the array's published arousal under
   playback is clamp-bound. X2 banked **zero** pull refs (P1 bankable
   frames 18 of 80). On the built-in, dominance p50 ran 0.29–0.79 and the
   correction stayed off the clamp (|ΔA| 0.04–0.35), and pull_refs
   reached 68–86. This is evidence toward knots that differ per capture
   path; it's recorded here and **not refit**. The 09-06 ladder
   requirement (≥ 2 tracks, ≥ 3 speech-only controls) stands, and it
   would now have to be per mic.

5. **Contamination scales with music level at the mic, on both mics.**
   The P1 music level ran −46.1 dBFS (A, built-in, 16 %), −25.5 / −25.4
   (B / B2, built-in, 75 %), −16.5 (X, array at ~0.6 m, 75 %) and −8.4
   (X2, array beside the laptop, 75 %). Across those, fresh P1 inferences
   went 1+1, then 15+17 and 12+11, then 24+25 (X2). Bankable frames went
   97 %, 50 %, 23 %. With AGC frozen at 2.0, the array beside the
   speakers hears the music ~17 dB hotter than the built-in, and −8 dBFS
   RMS may clip on peaks. Peak level is not published in the frame, so
   that can't be checked from the socket (**instrumentation gap**).

6. **§5 Q3: the blind-signature banner went silent on the loudest leg.**
   `envelope_advisory` fired on 53 / 13 / 12 of 80 P1 frames on A / B /
   B2, and on **0 of 80** on X2, the loudest room of the session. The
   detector requires `speech_ratio <= RTR_PLAYBACK_ADVISORY_SPEECH_EPS`
   (0.05). Because the array certifies the vocals, X2's speech never
   dropped that low, so the "music is out-reading the room" banner is
   blind exactly when it's most warranted. Recorded; the margin and
   epsilon are not touched.

7. **Pausing just before stopping the dashboard persists a
   music-inflated advisory anchor.** When the track is paused,
   `playback_active` flips false within one 5 s poll. The floor EMA (τ 60
   s) is still at the music's level at that moment, and the bridge takes
   it as the quiet anchor and persists it (`bridge.py` `update` →
   `_persist_anchor`). Final anchor files: A −48.1 (its P0 anchor was
   −59.5), X −32.8, B −24.4 (P0 −55.8), X2 −24.4. B2 kept its P0 value (−56.3); its dashboard stopped while the music was
   still playing, or within one poll of the pause. In normal operation
   the next session within `RTR_PLAYBACK_ADVISORY_ANCHOR_MAX_AGE_S` (12 h)
   would restore an anchor ~30 dB too high, and the banner could not
   fire. The real anchor was isolated today and is unaffected. **Filed for
   ROADMAP, not fixed.**

8. **The signature `source` stamp is recorded but not enforced**
   (carried from run sheet §I). `TrackSignatureStore._load` logs the
   stamp and uses the signatures regardless, and `_save` re-stamps with
   the current capture. Only the per-leg files kept this session's stamps
   honest. A fix changes which signatures get applied, and so the
   published valence/arousal: **REQUIRES-REVIEW**, ROADMAP.

9. **The signature store keeps learning after a leg ends.** X gained 5
   refs and 18 pull refs from about a minute of talking past DONE, and B2
   gained 13 refs and 12 pull refs from music left playing. That's not a
   defect. But any protocol that reads a signature file at leg end must
   snapshot it at DONE, as this entry does.

**Caveats.** One speaker, one room, one track, one sitting. Only the
built-in has a drift estimate: B→X2→B2 is ABA, with no X2′. The
drift bands are wide (P2 total-beyond band 77; P3 solo band 27), and
B2's speech certification ran lower than B's (P2 median 0.46 vs 0.75),
consistent with fatigue by the fifth leg. The "beyond ±0.25" tally
rewards affect that is pinned high as much as affect with range: on B
and B2 arousal sat past +0.25 on nearly every talking frame. The
range measure (arousal stdev) tied in both P2 and P3, so the verdict
rests on Q1 and on Q3's solo count, not on that tally. The array's
position changed between X and B, which is one more reason X is
evidence only. **The verdict covers the co-located deployment only**,
the one Block 1 was designed around, with the mic beside the speakers
that play the music. The built-in can't be moved away from its own
speakers; the array can, and a remote array placed nearer the people
than the speakers is a different deployment that wasn't tested. X
(~0.6 m off) heard the music ~8 dB quieter than X2 and still read
pair/4 at NEAR. That is weak, single-leg evidence that distance alone
doesn't rescue it. Echo cancellation was never exercised: the laptop's
speakers give the array no reference. The run sheet's open item, to
check against the XMOS user guide that the USB playback path is the
AEC reference, is still unchecked.

**Decision (pre-registered rule, §G): the built-in array stays the
everyday default.** Status quo: `RTR_INPUT_DEVICE` empty, and the
Windows default input is the built-in. `scripts/xvf3800_dashboard.py`
stays the XVF3800-only path, and README does not change its documented
start. `.env` is not edited. Block 2 was not run, so the recorded
decision carries one open item: the array's case might improve with the
speaker on its jack (AEC with a reference).

**Next, in order.** (a) Finding 7 into ROADMAP: seed the anchor only from
playback-inactive frames whose floor has had time to decay, or stop
persisting within one floor τ of a playback→inactive edge. It changes
advisory behaviour, not published sensor values, but it needs its own
test. (b) Finding 8 into ROADMAP as REQUIRES-REVIEW. (c) Publish a
per-hop peak/clip indicator alongside `loudness_dbfs` (instrumentation
for finding 5). (d) If the array's case is to be reopened: the XMOS
AEC-reference check, then Block 2 as written. Block 2 comes first
because AEC is the array's designed answer to this contamination and it
keeps the placement co-located, so it stays a like-for-like comparison. A
remote-array placement comparison, if still wanted afterwards, needs its
own pre-registered run sheet: talking marks measured from each mic, and
the question framed as deployment against deployment rather than mic
against mic. (e) Findings 1, 2 and 6 as
inputs to a playback-on calibration protocol (music clustering as
voices; the 3–12 dB floor ramp; the advisory's speech-epsilon
precondition). Each is a calibration event with its own measurement
plan, not a patch.

## 2026-09-23 (evening, 19:44–20:12) — XVF3800 four-leg control session: the AGC flattens affect; the bucket climbs on mic level, not on embedding drift

**Setup.** Solo founder, one quiet room, one sitting, continuous speech
in the same rough style on every leg — the §4 control protocol of
`docs/XVF3800-BASELINE-AND-SETUP-PROTOCOL.md`, run as written. JPad
(reference machine), branch `main` @ `cb70574`. Config is this machine's
`.env` over `config.py` defaults (`cluster_threshold` 0.70,
`min_interval_s` 2.0, `buffer_s` 90.0, `smooth_tau_s` 20.0,
`hysteresis_k` 3); `RTR_PLAYBACK_ENABLED=0` forced by shell env var
(`.env` has 1), so shadow mode throughout — `playback_active` false on
every frame of every leg, and the PROVISIONAL dominance knots in `.env`
were never exercised. XVF3800 firmware `VERSION 2 0 6`. **Non-gating.**

Founder launched each dashboard and did the talking; Claude verified each
launch (process command line + port), took the snapshots and did the
device control and the analysis. Each leg ran on a **fresh dashboard
process** — the 600 s `/ws` replay history would otherwise have mixed
legs. Snapshot tool: `leg_snapshot.py`, kept beside `xvf_host.exe`
outside the repo (drains the `/ws` replay once at leg end, saves derived
frames — no audio — and tabulates the five §4 measurements). Frames saved
locally to `data/xvf-legs/leg{A,B,C,D}.jsonl`, uncommitted by design.

Device indices this boot (they moved since 2026-09-13, as the protocol
warns): built-in MME `1`, XVF3800 WASAPI `15` (was 14), XVF3800 WDM-KS
`21` (was 25).

| Leg | Clock | Device | Device state | `PP_AGCGAIN` read-backs |
|---|---|---|---|---|
| A | 19:44–19:50 | built-in array, MME `1` | stock (no XVF in path) | 5.506 idle, before session |
| B | 19:52–19:57 | XVF3800 WASAPI 48 kHz `15` | **stock AGC** | 5.175 after leg |
| C | 19:58–20:04 | XVF3800 WDM-KS 16 kHz `21` | **stock AGC** | 3.856 after leg |
| D | 20:07–20:12 | XVF3800 WDM-KS 16 kHz `21` | **AGC frozen at gain 2.0** | 2.0 at start and end (see finding 6) |

All writes runtime-only; `SAVE_CONFIGURATION` not run. The device was
left frozen at gain 2.0 after the session (reverts on power cycle).

**The five measurements.** Loudness and valence/arousal over frames with
`speech_ratio >= 0.3`; dispersion "settled" = second half of each leg.

| | A: built-in | B: XVF WASAPI, stock | C: XVF WDM-KS, stock | D: XVF WDM-KS, AGC frozen |
|---|---|---|---|---|
| Frames / span | 180 / 6.0 min | 151 / 5.0 min | 164 / 5.4 min | 157 / 5.2 min |
| **1.** Loudness p10 / p50 / p90 (dBFS) | −37.5 / −34.4 / −33.0 | −25.0 / −24.2 / −23.3 | −23.9 / −23.2 / −22.6 | −31.5 / −29.4 / −27.9 |
| p90−p10 spread · stdev | **4.56** · 2.49 dB | 1.66 · 1.05 dB | **1.33** · 1.03 dB | **3.57** · 2.31 dB |
| corr(loudness, arousal) | +0.696 | +0.159 | −0.138 | +0.755 |
| **2.** Bucket frames | solo 118 · pair 60 · None 2 | solo 12 · pair 16 · 4 50 · **8 69** · None 4 | pair 12 · 4 22 · **8 123** · None 7 | solo 14 · pair 76 · 4 65 · None 2 |
| Trajectory | oscillates solo↔pair; **ends solo** | pair t+32 s, 4 t+64 s, **8 t+152 s**; ends 8 | pair t+14 s, **8 t+38 s**; ends 8 | pair t+32 s, 4 t+136 s; oscillates pair↔4; ends 4 |
| `raw_clusters` frames | 1: 178 | 1: 143 · 2: 4 | 1: 153 · 2: 4 | 1: 142 · 2: 13 |
| `crowd_weight` range · 2nd-half median | 0.00–0.35 · 0.05 | 0.00–0.63 · 0.35 | 0.00–0.64 · 0.38 | 0.00–0.48 · 0.22 |
| **3.** Dispersion, settled | 0.573–0.598 | 0.592–0.631 | 0.607–0.645 | 0.587–0.632 |
| **4.** Valence p5 / p50 / p95 | −0.353 / −0.035 / +0.288 | −0.251 / −0.007 / +0.169 | −0.255 / −0.008 / +0.191 | −0.123 / +0.041 / +0.297 |
| Valence ≥+0.25 · ≤−0.25 | 11 · 21 of 177 | 0 · 9 of 145 | 2 · 10 of 157 | 15 · 0 of 154 |
| Arousal p5 / p50 / p95 | −0.276 / +0.049 / +0.248 | −0.005 / +0.073 / +0.172 | −0.076 / +0.014 / +0.094 | −0.202 / −0.045 / +0.140 |
| Arousal stdev | 0.163 | 0.058 | 0.055 | 0.125 |
| Arousal ≥+0.25 · ≤−0.25 | 9 · 11 of 177 | 1 · 0 of 145 | 0 · 0 of 157 | 0 · 7 of 154 |
| **5.** Speech ratio median / peak | 0.88 / 0.97 | 0.89 / 0.96 | 0.88 / 0.95 | 0.88 / 0.96 |
| Noise floor (last) | never seeded | −54.2 dBFS | −47.6 dBFS | −43.1 dBFS |

The protocol's acceptance is met: four legs, recorded device state, five
measurements tabulated. No constant was changed.

**Findings.**

1. **Finding A (flat affect) is the AGC.** C→D, the only change being
   adaptation frozen at gain 2.0: loudness spread 1.33 → 3.57 dB, arousal
   stdev 0.055 → 0.125, corr(loudness, arousal) −0.14 → +0.76, frames
   clearing a ±0.25 cutoff 12 → 22. D lands near the built-in control
   (A: 4.56 dB, 0.163, +0.70). Leg A also answers §5 Q1's other half:
   the audeering model *does* produce range on this speaker when the
   capture path leaves level dynamics intact (52 cutoff crossings), so
   "the model is just conservative" is not the main story on this mic.
   The 2026-09-13 flatness was the AGC doing a speakerphone's job.

2. **Finding B (solo ratchet) is mostly a *level* effect through the
   crowd path's absolute-dBFS terms — not AGC-induced embedding drift.**
   The protocol's bonus hypothesis was that a continuously varying gain
   drives same-voice ECAPA scatter. Dispersion says no: C→D it barely
   moved (0.607–0.645 → 0.587–0.632), and all four legs, built-in
   included, sit in the same 0.57–0.65 band. What did move is level.
   With playback off, `HeadcountEstimator` computes
   `loud_term = ramp(loudness_dbfs, −45, −20)` and the babble target
   `log2 = 3 + 7·speech_ratio·loud01` on **absolute** dBFS
   (`headcount.py:444-473`; the floor-relative variant applies only
   while `playback_active`, per M4). Reconstructed from published
   frame fields, medians over each leg's second half:

   | Leg | loudness p50 | `loud_term` | saturation | smear | sat·smear | `crowd_weight` (observed) | babble target log2 |
   |---|---|---|---|---|---|---|---|
   | A | −34.4 | 0.42 | 0.31 | 0.67 | 0.21 | 0.05 | 5.50 |
   | B | −24.2 | 0.84 | 0.76 | 0.75 | 0.55 | 0.35 | 8.35 |
   | C | −23.2 | 0.87 | 0.67 | 0.78 | 0.52 | 0.38 | 8.26 |
   | D | −29.4 | 0.64 | 0.49 | 0.74 | 0.37 | 0.22 | 6.87 |

   `smear` is nearly flat across legs (0.67–0.78); `loud_term` doubles
   between the built-in and the XVF. And level acts twice: it raises
   `crowd_weight` *and* the babble target it blends toward. With
   `raw_clusters` overwhelmingly 1 (log2 0), the blend is roughly
   `crowd_weight × target`:
   A ≈ 0.05 × 5.5 ≈ 0.3 (solo), D ≈ 0.22 × 6.9 ≈ 1.5 (pair/4 border),
   C ≈ 0.38 × 8.3 ≈ 3.1 (bucket 8) — which reproduces the observed
   trajectories to first order (ignoring smoothing). The AGC matters to
   Finding B only because it pins the talker at its −23.5 dBFS target;
   freezing at gain 2.0 cost ~6 dB and took median `crowd_weight` from
   0.38 to 0.22.

   **The general statement: with playback off, microphone gain is a
   calibration input to the crowd path.** The `−45…−20` loudness ramps
   are absolute and were set on other capture paths; a hotter mic reads
   as a louder, denser room. This extends the 2026-07-06 pool finding
   (absolute-dBFS saturation false-firing under a fan) from *room noise*
   to *capture gain*. Filed as a finding — the ramp endpoints are not
   touched here and any change is a calibration event with its own
   protocol.

   Residual not accounted for: observed `crowd_weight` sits below
   sat·smear on every leg by a factor that differs (A ≈ 0.24, C ≈ 0.73),
   which is the `sep_collapse` term. `separation` is **not published** in
   dashboard frames (the frame carries dispersion/fragmentation/
   crowd_weight/raw_clusters/smoothed_log2 but not separation), so this
   factor cannot be attributed from the socket. Instrumentation gap.

3. **The 2026-09-13 path to `4` was different, and is still open.** On
   09-13, `raw_clusters` reached 2–4 with `crowd_weight` ~0.001 — the
   real-count path. Today `raw_clusters` read 1 on ≥ 91 % of frames on
   every XVF leg (2 on the rest, never higher) and the crowd path carried
   the climb. Continuous speech (today)
   versus natural speech with pauses (09-13) moves `speech_ratio`
   (0.88 vs 0.60), which feeds `saturation` directly; that is the leading
   candidate for why the crowd path was dormant then and dominant now.
   Not tested.

4. **Endpoint (B vs C): minor.** WDM-KS runs ~1 dB hotter and slightly
   tighter, with higher dispersion and a faster climb (8 at t+38 s vs
   t+152 s). Same regime; WDM-KS remains the preferred path (native
   16 kHz, no resampler).

5. **§5 Q2 — freezing the AGC costs no certification.** Speech ratio was
   0.88–0.89 median on all four legs. By the same token, the 09-13
   headline (0.60 median, "cleanest certification measured") did **not**
   reproduce as a *mic* property under continuous speech — the built-in
   array matched the XVF3800 exactly. The 09-13 figure reflects talking
   style; a natural-speech A/C pair would be needed to claim a
   certification advantage for the array.

6. **The §3 setup script lands on 2.012, not 2.0.** It writes
   `PP_AGCGAIN 2.0` *before* `PP_AGCONOFF 0` (correctly — gain applies
   regardless of adaptation), but adaptation is still live between the
   two calls and nudged the gain (3.524 → 2.0 → read back 2.012035). A
   second `PP_AGCGAIN 2.0` after the freeze held exactly (read 2 three
   seconds later, and 2 at start and end of leg D). 0.05 dB is
   negligible, but the protocol's stated purpose for the gain write is
   run-to-run comparability, so the script now re-pins after freezing
   and fails loudly if the read-back isn't 2. Fixed in the protocol
   doc's §3.

7. **Noise-floor margin (§5 Q3) — not readable from these legs.** Leg D's
   p50 sat 13.8 dB over its floor against
   `RTR_PLAYBACK_ADVISORY_DB_OVER_FLOOR=10.0`, but continuous-speech legs
   give the quiescent-window floor almost nothing to seed on: leg A never
   seeded it at all, and B/C/D landed at −54.2 / −47.6 / −43.1 dBFS —
   *rising* as gain fell, which is the wrong direction for a real floor.
   Treat these floors as unreliable; the margin question still wants the
   first XVF3800 playback session.

**Caveats.** One speaker, one room, one sitting; fixed leg order A→D
(fatigue or warm-up confounds D); continuous speech, unlike 09-13's
natural speech; stock gain wandered 5.5 → 3.5 across B and C, so B and C
are not at identical gain. The decomposition in finding 2 uses medians
of per-frame reconstructions from published fields, not the estimator's
internal values.

**Operating state going forward — founder decision, 2026-09-23.**
*Whenever the XVF3800 is used*, it runs on WDM-KS with the AGC frozen at
gain 2.0, and every session entry records "AGC frozen at gain 2.0". It
beat both stock endpoints on every measure here at no certification
cost. Applied automatically by `scripts/xvf3800_dashboard.py`, which
freezes, pins, verifies the read-back, resolves the WDM-KS index, and
refuses to start the dashboard on an unverified device state.

Deliberately **not** decided: which microphone is the everyday default.
On this session's evidence the built-in array out-scored the frozen
XVF3800 on both affect range (52 vs 22 cutoff crossings) and solo
headcount (ends `solo` vs `4`). The array's plausible advantages —
far-field pickup and echo cancellation under playback — were not
exercised (solo, near-field, shadow mode). That call waits for a
playback session comparing the two.

**Next, in order.** (a) Publish `separation` in the dashboard frame
alongside the other M4 observability fields, so `crowd_weight` can be
fully decomposed from the socket. (b) Decide, as a calibration question
with its own protocol, whether the playback-off crowd path should key on
floor-relative loudness the way the playback-on path already does — it
would make the crowd path mic-gain-invariant, but it changes published
bucket semantics (REQUIRES-REVIEW) and the pool-session evidence must be
re-checked against it. (c) A natural-speech A/D pair to settle findings 3
and 5. (d) Beam steering (§5 Q5) drops in priority: dispersion is the
same on the built-in array, so the array's re-steering is not what
distinguishes it.

## 2026-09-06 (evening, 20:01–23:02) — first four-person live session on the reference machine: the DJ holds for three hours, the bucket never does

**Setup.** Founder + 3 guests (**known N = 4**, founder-reported), JPad,
`Microphone Array on SoundWire D`, quiet apartment, social evening —
**non-gating**. Branch `main` @ `9ec06ea`; **M7 unmerged**. Full dashboard
with playback enabled, Spotify Connect target `JPAD` — the laptop's own
speakers, so mic and output were co-located (the loudest contamination case,
chosen deliberately over the two Echo devices available). Config is this
machine's `.env` over `config.py` defaults: `cluster_threshold` 0.70,
`min_cluster_frac` 0.10, `smooth_tau_s` 20.0, `hysteresis_k` 3,
`min_interval_s` 2.0, `buffer_s` 90.0, mapping dwell 30 s,
`min_headcount_confidence` 0.35, and the **PROVISIONAL** dominance knots
`LO=0.022 / HI=0.050`.

Founder asked for the run; Claude launched the dashboard and did the
analysis afterwards. Guest arrival/departure times were **not recorded** —
see open item (d). Chronologically this session **follows** the capture
session in the entry below, which finished its four takes and its commits
shortly before 20:00; the explicit clock times in both headings are the
ordering, not the words "evening" and "night".

**What ran.** Three hours one minute, **zero provider errors**.

| | |
|---|---|
| Recommendations selected | 181 |
| Pushed at a track boundary | 44 (gentle-DJ held the other 137) |
| `played_through` | 43 |
| Vetoes | 4 skip + 3 manual → override rate **7/50 = 0.14** |
| Annotations | 6 good / 1 wrong |
| Presence gate | 39 occupied (38 `fresh`, 1 `handoff`), 4 `absent` excluded |
| Tiers selected | high 103 / low 41 / mid 37 |

The selector drew from the curated pools throughout — MF DOOM out of Hip-Hop
high, Oscar Peterson / Ella / Sinatra out of Jazz, Michael Jackson out of
Pop high, a Beethoven cello sonata at `('pair','low','mid')`. Nothing
drifted to Spotify autoplay.

**Findings.**

1. **The playback loop is durable.** Three hours unattended, no
   `ProviderError`, no degrade to shadow, no lost label. The presence gate
   did its job unprompted: 4 completions were marked `absent` and excluded
   from the rates rather than banked as weak positives.

2. **Headcount under-published against known N = 4, all evening.** Buckets
   across all 181 selections, read off the fired rulebook cell:

   | bucket | selections | share |
   |---|---|---|
   | `solo` | 98 | 54 % |
   | `pair` | 60 | 33 % |
   | `4` | 23 | 13 % |

   It never published above `4`. By 30-minute bin the `4` readings cluster
   20:30–22:30 (peak 10/30 in the 22:00 bin) and vanish at either end, which
   is at least consistent with guests arriving and leaving — but with no
   logged ground-truth times that is a story, not a measurement.

   **Judged against the right claim.** The founder-approved re-wording of
   2026-07-15 (`docs/M7-CHARTER-REVISION.md`, on the M7 branch) sets M7's
   bar at *"2–4 people in ordinary conversation read as pair-to-small-group
   and never inflate into a crowd"*, and explicitly **drops "trio publishes
   3"** as a pass condition — exact small-N counting is declared out of
   reach on a consumer mic. So the interesting deviation here is **not**
   that the count was inexact. Never-above-4 and never-a-crowd both **held**
   all evening. What is off-claim is `solo` at **54 %**: that is below the
   "pair-to-small-group" floor, not merely short of exact. Note also that
   this ran on `main`, which has **no rung 3** — so the 21 records of
   finding 3 sitting at raw log2 ≈ 1.585 (exactly three speakers) had
   nowhere to land and were rounded to `pair` or `4`. That is an argument
   **for** the merge, not evidence against M7; the claim itself is untested
   here, because the code that makes it was not running. Testing it is
   `docs/M7-PART-F-RUN-SHEET.md`.

3. **Two separable causes, and the smoother is the smaller one.** Over the
   59 corpus records carrying state, raw clustering read **one cluster in
   35/59**. But when it did resolve 3–4 speakers the published bucket still
   lagged: of the **21** records whose `recent_raw_log2` window reached
   ≥ 1.585 (3+ speakers), published was `pair` 15, `4` 4, `solo` 2. Worst
   single case: `recent_raw_log2` held `[2.0]×5` — four clusters across five
   consecutive submissions — while `smoothed_log2` sat at 1.390 and the
   frame published `pair`. Median (max recent raw − smoothed) is only 0.074
   though, max 1.833: the lag bites hard but rarely. The dominant term is
   that raw itself read 1.

4. **`fragmentation` says the buffer was confetti, not merged voices.**
   `fragmentation` is the fraction of segments in **mass-failing stray
   clusters** (`headcount.py:421`), so high means most evidence was rejected
   by the proportional floor. Grouped by raw cluster count:

   | raw_clusters | n | frag (med) | dispersion (med) |
   |---|---|---|---|
   | 1 | 35 | **0.887** | 0.548 |
   | 2 | 11 | 0.722 | 0.487 |
   | 3 | 10 | 0.440 | 0.528 |
   | 4 | 3 | 0.448 | 0.539 |

   In the single-cluster majority, ~89 % of buffered segments sat in
   clusters that failed the 10 % mass floor. **Inference, not established:**
   four overlapping speakers over co-located music produce many short
   sub-threshold clusters, and `min_cluster_frac` rejects them — a different
   mechanism from the "very similar voices merge" trade the threshold
   doctrine describes. The 2026-07-06 pool entry recorded the opposite
   failure (`pair` → `16`). Nothing here justifies touching a constant; it
   justifies a protocol. See open item (c).

5. **`main`'s `sep_collapse` misfire did not express.**
   `headcount_crowd_weight` was **exactly 0 in all 59 records**, and every
   error ran *downward* — the misfire inflates upward. So this corpus is not
   contaminated in the direction the entry below's finding 1 predicts. That
   is luck, not process: it was still captured on the branch that entry said
   not to capture on.

6. **M6 ran in the field here for the first time, on the provisional
   knots.** 17 of 51 records carried a live correction, basis `pull` **11** /
   `standalone` 6 — the pull estimator accumulated genuine speech-over-music
   samples rather than living on the cold-start prior. |ΔV| med 0.077 /
   max 0.600, |ΔA| med 0.045 / max 0.600, with **two corrections pinned at
   the `RTR_MUSIC_MAX_CORRECTION=0.6` cap**. Dominance `m` was median 0.000
   with 17/51 at or above the provisional `HI=0.050` — bimodal here, not a
   gentle ramp. The signature store grew **3 → 54 tracks, 37 carrying
   `pull_refs`**. This is the largest pull corpus yet on these knots and it
   still does **not** meet the promotion bar (≥ 2 tracks and ≥ 3 speech-only
   controls, run as a ladder); the knots stay PROVISIONAL and `config.py`
   stays untouched.

7. **Selection genre attribution is lost on the queue path.** 49 of 50
   override records carry `genre: null, tier: null`. `controller.py:303`
   assigns `self._now = new` straight from `provider.now_playing()`, whose
   `Track` is unstamped by construction (`provider.py:62–67`: "Stamped by
   TrackSelector, None straight off the provider"). Only the immediate
   `_play_now` path (`controller.py:372`) writes a stamped track, and the
   next 5 s poll overwrites it — which is why exactly one record survived
   with `Rock/high`. **Consequence:** M5's per-cell pool weighting gets no
   genre evidence from the strongest label set the project has collected.
   `recommendation.matched_cell` and `genre_pool` survive on every record,
   so single-genre cells are recoverable offline by inference; multi-genre
   pools (`['Soft Rock','Rock']`) are not. Records are already
   `schema_version` 2 and both fields exist — the fix is a fill, not a
   schema change.

8. **Envelope, with the speakers next to the mic.** `speech_ratio` median
   0.38 and loudness median −28.3 dBFS against a noise-floor median −27.7 —
   the room stayed audible over its own output all evening. The quiet anchor
   persisted once at 20:02 (−35.1 dBFS) and never re-anchored, which is
   correct: it only re-anchors on quiet windows. No advisory complaint was
   recorded in either direction.

**What this session produced.** `data/overrides/2026-09-06.jsonl` (50 lines),
`data/annotations/2026-09-06.jsonl` (7), and the signature store at 54
tracks — all local by design. No code and no config changed.

**Open, in priority order.** (a) **Merge M7** — only part (f) remains
(parts 0/(a)/(b)/(d)/(e) passed 2026-07-12; part (c) closed 2026-08-09 as a
defensible pass under the revised charter). Flagged by two consecutive
sessions now; this one captured a three-hour corpus on `main` anyway. The
run sheet for part (f) is `docs/M7-PART-F-RUN-SHEET.md` — it wants a 4–6
person gathering, because the checkpoint that matters (`matched_cell` on
rungs `3` / `6`) is unobservable below 3 occupants.
(b) **Fill the attribution on the queue path** (finding 7) — cheap,
additive, and every session until it lands produces genre-blind strong
labels. (c) **The fragmentation hypothesis needs a protocol, not an
opinion:** a known-N room is the only way to test whether `min_cluster_frac`
is what collapses a crowded buffer. Protocol shape — capture a known-N
session to WAV, record per-window raw cluster **mass distribution** alongside
`fragmentation`, then sweep `min_cluster_frac` offline over that recorded
buffer and report how the published bucket moves. Acceptance is the sweep
existing and being reproducible, not any particular number. Human-run
capture. (d) **Log ground truth next time** — arrivals and departures by wall
clock. Without it a known-N session supports only aggregate claims, which is
most of why finding 2 stops where it does.

**Process errors this session, recorded so they are not repeated.** Claude
launched the live-mic dashboard session; it was founder-requested and
non-gating, but CLAUDE.md's "never start a live mic session yourself" is
written without that exemption, and the boundary is worth restating rather
than eroding. The corpus was captured on `main` against the previous entry's
open item (c). And during analysis Claude twice reported a number off a
**guessed field name** before reading its definition — `pull_samples` (the
field is `pull_refs`, producing a false "0 tracks with pull samples") and
`fragmentation` read as cluster *balance* when it is stray-cluster *mass*,
which inverted the finding. Both were caught and corrected before this entry
was written; the cheap habit is to read the field's definition first.

## 2026-09-06 (night) — the solo→pair split taken offline: two independent causes, and the room is the smaller one

**Setup.** Solo founder, JPad, `Microphone Array on SoundWire D` opened
natively at 16 kHz (no resampler), quiet apartment, no music, DJ inert,
**dashboard not running**. Branch `headcount-solo-split-instruments` off
`main` (M7 unmerged). Four 90 s WAV captures, all continuity ≥ 99.8 %,
written to `data/captures/` (gitignored, local by design). Founder executed
every capture; the analysis is offline and touched no microphone.

Prompted by the founder's observation that the earlier sessions ran with the
laptop ~2 ft from a wall and corner, and the laptop has since moved to the
centre of the apartment — i.e. open item (c) of the entry below, with a
specific hypothesis attached.

**New instruments** (`scripts/capture_room_wav.py`,
`scripts/analyze_headcount_wav.py`, `docs/HEADCOUNT-SOLO-SPLIT-PROTOCOL.md`).
Capture runs through `MicSource`, so the WAV carries the real path including
any driver-side processing; each file gets a provenance sidecar. Analysis
replays the engine's VAD/window/submission schedule through the same
estimator and smoother. Both are measurement-only and change no constant.
**Replays mirror `Config.from_env()`** — this machine's `.env` over
`config.py` defaults: `window_s` 5.0, `hop_s` 2.0, `vad_threshold` 0.5,
`cluster_threshold` 0.70, `buffer_s` 90.0, `min_interval_s` 2.0,
`min_speech_ratio` 0.2, `min_cluster_frac` 0.10.

The analysis reports **`scatter`** — all-pairs cosine distance over the final
buffer. `dispersion` is measured *within* clusters, so it is computed after
any split and understates the spread that caused it; `scatter` is
clustering-independent and directly comparable to the ~0.35 clean-audio /
~0.6 laptop-mic same-speaker figures already recorded in `headcount.py`'s
min-mass comment.

**Findings.**

1. **The bucket inflation is `main`'s sep_collapse misfire, and M7 kills it
   on every file.** Same WAV, same config, only the `sensing` package
   differing (a git worktree of `milestone-7-stable-middle` on `PYTHONPATH`):

   | branch | buckets | raw_clusters | dispersion | scatter | crowd_weight max |
   |---|---|---|---|---|---|
   | `main` | solo 11 / **pair 24** / **4** 8 | 1 ×43 | 0.497 | 0.531 | 0.313 |
   | M7 | **solo 43/43** | 1 ×43 | 0.497 | 0.531 | **0.0** |

   The clustering-side numbers are identical to three decimals across
   branches — the control proving the crowd path is the only thing that
   moved. Mechanism: `separation_score` returns 0.0 when there is a single
   cluster (silhouette undefined, `len(np.unique(labels)) < 2`), and `main`'s
   `sep_collapse = 1.0 - separation/0.25` reads that 0.0 as **maximum**
   collapse — a perfectly clean solo scores identically to total babble.
   With `sep_collapse` pinned at 1.0, `crowd_weight` = saturation × smear
   ≈ 0.53 × 0.52 ≈ 0.28, `log2_babble` ≈ 6.9, and the estimate lands on
   log2 2.06 → bucket `4`. It ratchets upward as the buffer fills, which is
   the README's M2-era "solo → pair → 4 → 8 as the evidence buffer filled"
   signature arriving by a different route. M7's fix (`separation is None`
   → `sep_collapse = dispersion_signal`, over the recalibrated ramp
   `(threshold, 1.3·threshold)`) reads 0 at our dispersion, so nothing leaks.
   `confidence` sat 0.35–0.39 on `main`, just clearing
   `RTR_MAPPING_MIN_HEADCOUNT_CONFIDENCE=0.35` — these inflated readings were
   being consumed by the mapper, not discarded. **This is hard evidence for
   the entry below's next-step (c): no solo corpus on `main` from this
   machine.**

2. **Four controlled captures; `raw_clusters` 2 never reproduced.** All four
   read one cluster on every window, and `solo` 43/43 under M7:

   | condition | scatter | dispersion | ≥0.70 | clusters at 0.70 | raw | level |
   |---|---|---|---|---|---|---|
   | A centre, still | 0.531 | 0.497 | 7.0 % | 1 | 1 ×43 | −31.1 |
   | E centre, still (repeat of A) | 0.508 | 0.478 | 3.2 % | 1 | 1 ×43 | −34.0 |
   | B wall+corner, still | 0.558 | 0.546 | 5.7 % | 1 | 1 ×43 | −34.2 |
   | F centre, natural speech + movement | 0.589 | 0.542 | **17.7 %** | **4** | 1 ×43 | −34.6 |

   Both live sessions produced `raw_clusters` 2 (afternoon 0.551 on `main`,
   evening 0.588 on M7). Four seated captures did not.

3. **First measurement of this mic's solo scatter, and posture beats
   position roughly 2:1.** The A/E gap — identical conditions, 16 minutes
   apart — is **0.023 scatter / 0.019 dispersion**, and that is the session's
   noise floor. Against it: movement moves scatter **+0.070 (≈3×)**,
   position **+0.038 (≈1.6×)**. Position is therefore *not established* by
   this session: n = 1 per cell at 1.6× a two-sample noise estimate is not a
   finding, and it is the smaller of the two effects. This inverts the
   hypothesis that opened the session.

4. **Movement does form extra clusters; the min-mass floor correctly rejects
   them.** F produced 4 clusters at the 0.70 cut, but `fragmentation` stayed
   ≤ 0.066 with one cluster holding ~94 % of segments. "A solo speaker's
   debris stays debris" — the proportional floor doing exactly its job. The
   live sessions' 2 clusters were *balanced* (both clearing the 10 % floor);
   nothing here came close to that shape.

5. **Buffer density is not the missing variable.** Hypothesis: a live session
   banks fewer segments (natural pauses fail the speech-ratio gate), so
   debris more easily clears the proportional floor. Tested on F by varying
   `min_interval_s` — 2.0 / 6.0 / 10.0 s giving 179 / 66 / 39 buffered
   segments — and `raw_clusters` stayed 1 in all three. Diagnostic sweep
   only; no config changed and none proposed.

6. **The 0.70 cut is cliff-adjacent, and the sub-threshold structure is
   noisy.** Threshold sweeps (diagnostic, not a tuning result): A
   `0.50:16 0.60:5 0.65:4 0.70:1`, E `0.50:15 0.60:3 0.65:1 0.70:1`, F
   `0.50:22 0.60:11 0.65:7 0.70:4`. Two takes that should be identical gave
   7.0 % vs 3.2 % of pairs over the cut and 4 vs 1 clusters at 0.65. Any
   future claim about this threshold needs many more takes than four.

7. **Level variance is take-to-take, not positional.** A −31.1, B −34.2,
   E −34.0, F −34.6 dBFS. B's quiet reading initially looked like a corner
   effect; E reproduced it in the centre, so it is seating distance drifting
   between takes. Boundary reinforcement would predict the corner *louder*,
   which is a further reason not to read finding 3's +0.038 as geometry yet.

**What this session produced.** Two scripts and a protocol doc (committed);
four WAV + sidecar pairs and five result JSONs in `data/captures/` (local).
The WAVs make every number above re-derivable without another live session,
which was the point.

**Open, in priority order.** (a) The split still has **no offline
reproduction**. Decisive next test: run the dashboard and the capture script
*simultaneously*, then compare the dashboard's live `raw_clusters` against
the same 90 s analysed offline — if they disagree on identical audio, the
split lives in the engine path rather than the acoustics, which is chaseable
in code. (b) Position is unresolved at 1.6× noise and is now the *lower*
priority of the two acoustic candidates; it needs repeats per cell before it
is anything. (c) Merge M7 before any further solo corpus is captured on this
machine — finding 1 makes this urgent rather than advisable.

**Process errors this session, recorded so they are not repeated.** The
capture script's `\r`-updated progress counter emitted ~900 lines (32 KB) for
one 90 s take when stdout was not a tty; fixed in-session (tty-aware, 10 s
cadence otherwise). The system `python` on this machine has no numpy, so the
venv interpreter must be named explicitly in every protocol command — this
cost the first attempt at condition A. And Claude ran a 2 s microphone
capture while verifying the progress fix, contrary to the "never start a live
mic session yourself" rule in CLAUDE.md; the file was deleted immediately.
The rule is easy to violate under the heading of a "plumbing check".

### Addendum, same night — open item (a) attempted: the split *does* reproduce offline, and 90 s was the wrong capture length

**Setup.** Dashboard running from the same branch (shadow mode, cold start),
plus a one-off scratch recorder — kept out of the repo — that captured room
audio and the `/ws` frame stream in a single process, waiting for
`headcount_status == "ready"` before starting its clock and filtering the
bridge's 300-frame history replay by wall-clock timestamp. 90 s, natural
speech with movement, centre of the room. Both processes opened their own
stream on the array; continuity 99.9 %, −31.7 dBFS.

1. **First offline reproduction of `raw_clusters` 2.**

   | | raw_clusters | dispersion | scatter | ≥0.70 |
   |---|---|---|---|---|
   | live dashboard | 1 ×43 | 0.579 | — | — |
   | same window, offline (`main`) | **{1: 34, 2: 9}** | 0.558 | **0.637** | **30.7 %** |
   | same window, offline (M7) | {1: 34, 2: 9} | 0.558 | 0.637 | 30.7 % |

   The nine 2-cluster windows are t = 73–89 — the last nine — with
   `fragmentation` 0.03–0.12 and `confidence` 0.44–0.48. These are two
   mass-passing clusters, not the debris of finding 4 above.

2. **Scatter is the driver, and it is a threshold effect at the 0.70 cut.**
   The session's ladder, all solo, same machine, same mic, same night: still
   0.508–0.558 → never splits; movement 0.589 → 4 clusters but every one
   fails the mass floor; natural speech 0.637 → two mass-passing clusters.
   This supersedes the position framing entirely. **Position was never the
   driver; speaking style is**, and the mechanism is that scatter has to
   climb far enough for average linkage to separate two groups that both
   clear the 10 % evidence floor.

3. **The split is a steady-state property of a saturated buffer, and 90 s is
   too short to see it.** Sizing captures to `buffer_s` was wrong: a 90 s
   file *reaches* saturation only at its final instant, so each of the four
   captures above had roughly one window at steady state. This capture had
   nine, and every one of them split. It also explains the evening live
   session's `pair` 20/20 on M7 — a long-running session sits in that regime
   continuously rather than touching it once. **Protocol correction: these
   captures want 4–5 minutes, not 90 seconds.**

4. **Correction to finding 1 above: M7 smooths the split, it does not prevent
   it.** On this file M7 reads `solo` 42 / `pair` 1 — the EMA and 3-update
   hysteresis absorb nine split windows and flip once at the very end. M7's
   fix addresses the *crowd-path inflation* (a single clean cluster scored as
   babble); it does nothing for a buffer that genuinely splits, and sustained,
   M7 reads `pair` too. That is exactly what the evening session recorded.
   Finding 1's "M7 kills it on every file" is true of those four files
   because none of them split; it is not a general claim.

5. **The live-vs-offline comparison is confounded; open item (a) is NOT
   settled.** The dashboard and the recorder each opened a *separate* stream
   on the array, so they did not receive identical samples — live dispersion
   0.579 vs offline 0.558, a gap sitting right at the session's A/E noise
   floor of 0.019–0.023. The live/offline disagreement therefore cannot be
   attributed to the engine path. Settling (a) honestly requires the engine
   to consume a *file* rather than a microphone, i.e. a file-backed source in
   `src/sensing/audio.py` — REQUIRES-REVIEW, not attempted.

   Sideways observation worth its own test: two concurrent streams from this
   array produced measurably different embedding spread from the same room
   and the same seconds. That is a capture-path (protocol candidate 2)
   result arriving by accident, and it is unexplained.

**Open items, revised.** (a′) Confirm the split across a properly saturated
buffer — 4–5 min natural-speech capture; not yet run. (b′) Settle
live-vs-offline with a file-backed source (REQUIRES-REVIEW). (c′) Merge M7
before further solo corpus, still standing, but now understood as fixing
crowd-path inflation only — it does not make a genuinely split buffer read
`solo`. (d′) The concurrent-stream difference in (5), unexplained.

### Addendum 2, same night — the 4-minute capture REFUTES addendum 1's finding 3

Ran (a′). 239.9 s of natural speech, centre of the room, single stream
(dashboard stopped first, given (d′)), −33.5 dBFS, 118 analysed windows, 154
segments buffered, scatter 0.623 with 27.9 % of pairs over the cut — the same
spread as the capture that split.

1. **There is no saturated-buffer regime. Addendum 1 finding 3 is wrong.**
   `raw_clusters` came back `{1: 115, 2: 3}`, and the three split windows are
   **t = 11, 15, 17 s — the start, when the buffer is nearly empty** — then
   never again across ~100 saturated windows. In the 90 s capture the splits
   fell in the tail; here they fall at the head. Addendum 1 generalised from
   one file in which they happened to land late. What the split actually is:
   **an intermittent artifact of a scatter distribution straddling the 0.70
   cut**, firing in a small fraction of windows (3/118 ≈ 2.5 % here, 9/43 in
   the 90 s file) at unpredictable times.

2. **Early-session over-split is real, and the mechanism inverts the one the
   code documents.** `headcount.py`'s min-mass comment introduces the
   proportional floor because the absolute floor "fails at buffer scale" —
   with 100+ segments, 2-segment fragments accumulate. The converse is
   equally true and previously unrecorded: with a nearly *empty* buffer the
   10 % floor is trivially cleared (2 segments of ~12 is 17 %), so debris
   counts as a person. **The floor's protection scales with buffer size, so
   the estimator is most over-split-prone in the first ~20 s of any
   session.** Note also that `confidence` was *higher* on the three wrong
   windows (0.78 / 0.65 / 0.64) than on correct ones, because `separation` is
   well-defined and good precisely when it wrongly splits — an honest-
   uncertainty inversion worth remembering.

3. **M7 absorbed all of it: `solo` 118/118, `crowd_weight` 0.0.** `main` on
   the same file read `solo` 81 / `pair` 37 via the sep_collapse misfire
   (`crowd_weight` max 0.172). On four minutes of natural solo speech M7 is
   correct throughout and `main` is wrong a third of the time. This
   strengthens (c′) rather than changing it.

4. **The original sustained phenomenon is still unreproduced.** The evening
   session's `pair` 20/20 with `raw_clusters` 2 *on M7* has no counterpart
   here: four minutes of the same activity produced three split windows total
   and never moved M7's bucket. Across six captures tonight — two positions,
   three speaking styles, three buffer densities, 90 s and 240 s — nothing
   produced a *sustained* two-cluster regime. Whatever did, in that session,
   remains unidentified.

**Open items after addendum 2.** (a″) Sustained `raw_clusters` 2 is still
unreproduced offline; the untested remaining difference is the live engine
path, which stays blocked on a file-backed source (REQUIRES-REVIEW) since the
two-stream comparison in addendum 1 (5) was confounded. (b″) Early-session
over-split (finding 2) is a newly recorded behaviour and deserves its own
look — it is cheap to characterise from the captures already in
`data/captures/`. (c′) unchanged and now better evidenced. (d′) unchanged.

## 2026-09-06 (later) — dominance-ramp recalibration on the Lenovo: the M6 pull estimator is alive here, on provisional knots

**Setup.** Same room/mic/speakers as the morning entry, now on
`milestone-7-stable-middle` with **`main` merged in locally (not
pushed)**. The merge was forced by a real gap: the milestone branch
predates `234de7f` (truststore at the entry points) and `f07a2df`
(signature schema v3 source stamp), so on this machine Spotify
hard-failed TLS (`CERTIFICATE_VERIFY_FAILED` — no `inject_os_truststore`
anywhere in `src/` on the branch) and any signature written would have
been v2, unstamped. Post-merge: 291 tests green, rescue still defaulted
off. Founder executed every live step; DJ inert; ladder signatures
redirected to a scratch file so the real
`data/track_signatures-lenovo.json` was not polluted by refs measured
across four volumes.

**The ladder** (single track on repeat, Taylor Swift "Welcome To New
York (Taylor's Version)", Spotify app 100 %, 40 s per take):

| take | high-band mean | p10 | max | loudness | speech_ratio |
|---|---|---|---|---|---|
| speech only (control) | 0.0132 | 0.008 | 0.0198 | −38.7 | 0.755 |
| speech+music, 56 % | 0.0317 | 0.0241 | 0.0446 | −32.4 | 0.649 |
| speech+music, 76 % | 0.0475 | 0.0422 | 0.0556 | −28.7 | 0.294 |
| music only, 56 % | 0.0655 | 0.0391 | 0.0982 | −32.3 | 0.0 |
| music only, 76 % (×3) | 0.0572 / 0.0389 / 0.0541 | — | 0.083 | −30.8 / −32.5 / −29.5 | ~0 |

**Findings.**

1. **The dominance proxy is a *fraction*, so speech suppresses exactly
   the signal the correction needs.** Music-only reads high-band 0.050–
   0.066; add a talking human and the same music reads **0.032**. Speech
   energy is low/mid-band and dilutes the ratio. The windows that most
   need correcting are the ones where the evidence for correcting them
   is weakest. This is structural, not a mis-set knob — worth considering
   whether an *absolute* high-band energy measure (or a ratio against the
   noise floor) is the better dominance signal. Flagging as a candidate,
   not proposing a change: it is published-sensor-semantics territory.

2. **Volume is a weak lever on this hardware, and it trades against
   certification.** 56 % → 76 % Windows volume moved mic-side loudness
   only **1.5 dB** and moved high-band share *down* — laptop speaker DSP
   is evidently compressing. Meanwhile `speech_ratio` fell **0.649 →
   0.294**: louder music buys dominance and costs the VAD. Three
   music-only takes at a fixed 76 % spread 0.0389–0.0572 (loudness 3 dB),
   so **song section dominates the volume axis entirely**. Any future
   knot work must average across sections, not sample one.

3. **Knots applied to `.env` (this machine only):
   `RTR_MUSIC_DOMINANCE_LO=0.022`, `RTR_MUSIC_DOMINANCE_HI=0.050`**
   (committed defaults 0.05/0.30 are the Mac's and were left untouched
   in `config.py`, per the calibration-constant rule). Calibrated on the
   *speech-over-music* band rather than the music-only band, since that
   is the band the pull estimator consumes.

   **Verified live, and it works:** with the new knots,
   speech-over-music at ~68 % measured `dominance_mean` **0.296** (was
   0.000), `pull_refs` went **0 → 4 → 6**, and
   `emotion_correction.basis` read **`pull` on 10/10** corrected frames
   (applied correction valence −0.023, arousal +0.001; measured
   `pull_valence` 0.0229, `pull_arousal` 0.3799). M6's primary estimator
   has never run on this machine before today.

4. **The knots are provisional, and the reason is in the data.** Three
   speech-only control takes produced maxima of **0.0198, 0.0298,
   0.0346** — a rising upper tail that crosses the `LO` of 0.022 that
   was fitted on the first of them. Speech-only and speech-over-music
   overlap at the tails (speech-only max 0.0198 vs speech-over-music min
   0.0184 in the 56 % pair). Consequences: some speech-only windows will
   register non-zero m, and the low tail of speech-over-music (p10
   ≈ 0.024 at 56 %) still falls under `m_max` 0.1 and is absorbed as
   clean baseline. The knots are a working improvement over knots that
   were provably wrong here, **not a settled calibration**. Before they
   are trusted: re-run the ladder on ≥2 more tracks, average over
   sections, and take ≥3 speech-only controls to bound that tail.

5. **The morning's 0.018 reading remains unexplained.** This morning the
   same track at −31.1 dBFS measured high-band mean 0.018 with dominance
   pinned at 0; tonight the same track at comparable level measured
   0.039–0.066. Tonight's section variance (±20 %) does **not** span the
   gap. Candidates not distinguished: a Spotify normalisation/EQ setting,
   a Windows audio-enhancement toggle, or a genuinely different section.
   Recorded as an open discrepancy rather than rationalised — it is a
   caution that this path's spectral behaviour is not yet stable enough
   to hang a calibration on.

6. **M7 does not fix this laptop's solo→pair overcount.** Clean solo,
   no music, on the merged M7 branch: **`pair` on 20/20 frames**.
   Diagnostics: `raw_clusters` 2, `dispersion` **0.588**, `separation`
   0.156, `fragmentation` 0.07, `crowd_weight` **0.0**,
   `rescued_clusters` 0. M7's machinery is working exactly as specified —
   the sep_collapse misfire is dead and the crowd path is silent at this
   dispersion (the recalibrated ramp starts at threshold 0.70; 0.588
   sits below it). But M7 targets *crowd inflation*, not raw
   over-segmentation: one voice splits into two clusters that both clear
   the min-mass floor. This is charter-compliant — "never inflate into a
   crowd" holds, and exact counting was explicitly deferred — but it is
   a live product fact for this machine: **a solo founder feeds `pair`
   into the rulebook**, and every recommendation and annotation captured
   solo on this laptop inherits that. Worth deciding whether solo-on-this-
   mic deserves its own investigation before corpus accumulates here.

**Process errors this session, recorded so they are not repeated.**
`pkill -f "python.exe -m dashboard"` does not kill Windows processes from
Git Bash; it failed silently, the replacement dashboard died on
`[Errno 10048] address in use` after printing its startup banner, and two
verification takes were measured against the **stale process with the old
knots** before the discrepancy (dominance 0.0 where the arithmetic said
0.09) exposed it. Use `Get-CimInstance Win32_Process | Stop-Process`, and
**always confirm the serving process is the one you just started** — the
banner is printed before `uvicorn` binds, so it proves nothing.

**Open, in priority order.** (a) Re-run the ladder across ≥2 tracks and
≥3 controls before treating the knots as calibrated; (b) settle the
morning/evening spectral discrepancy; (c) decide whether the solo→pair
reading on this mic gets its own investigation, given it colours all
solo corpus captured here; (d) the M7 branch still needs only part (f)
before merge — this session did not touch that, and nothing was pushed.

## 2026-09-06 (afternoon) — calibration session: RTR's first run on the Lenovo (JPad)

**Setup.** Solo founder, quiet closed room, laptop mic
(`Microphone Array on SoundWire D`, 16 kHz, no resampler), music on the
laptop's own speakers via Spotify Connect (`JPAD`), DJ inert (empty
mapping via a session-only `RTR_PLAYBACK_PLAYLISTS_PATH`; `.env`
untouched). Branch `main` (M7 unmerged). Purpose: establish this
machine's baselines before continuing the project here — the Mac's
numbers do not transfer.

**Findings.**

1. **The machine is roughly 3–4× the Mac's headroom, and passes
   `--concurrent`, which the Mac never has.** Emotion 0.34 s mean /
   0.36 s p95 (Mac: 0.66 / 0.66). `--fallback`: headcount 0.23 / 0.25
   (Mac: 1.00 / 1.02), emotion overall 0.35 / 0.39. `--concurrent`:
   headcount 0.25 / 0.30, emotion 0.40 / 0.42. So the aggressive `.env`
   already in place here — `RTR_HEADCOUNT_MIN_INTERVAL_S=2.0`,
   `RTR_TORCH_THREADS=0` — is *earned* on this hardware, not a leftover
   to reconcile with the Mac's gate config. `pytest`: 280 passed.

2. **The engine ran deaf for seven minutes and said nothing.** The
   first dashboard instance opened its stream cleanly, logged
   `capturing from 'Microphone Array on SoundWire D'`, and then
   delivered near-silence: loudness never above −41.5 dBFS,
   `speech_ratio` 0.000 across the entire 300-frame history,
   `valence`/`arousal`/`headcount_bucket` null throughout — through
   90 s of deliberate speech. The hardware was fine the whole time: a
   direct `sd.InputStream` on the same device read RMS −31.5 dBFS
   (peak −11.9), and the project's own `MicSource`, driven standalone,
   filled its ring at **99.8 % of real time** at RMS −36.8 dBFS with
   `dsp.analyze` agreeing. A plain restart fixed it — same device, same
   config, `speech_ratio` 0.72 mean afterwards. Root cause not
   isolated (PortAudio/MME stream stalling at startup is the working
   hypothesis; the SoundWire array may still have been initialising).
   **The observability gap is the real finding:** `MicSource._callback`
   (`audio.py:165`) discards PortAudio's `status` flag, and nothing
   anywhere asserts "am I receiving anything?", so a deaf engine is
   pixel-identical to a quiet room. This is the macOS-permission
   failure mode from the README, reproduced on Windows without the
   permission. Candidate: warn when N consecutive windows sit at
   `speech_ratio == 0` *and* below a plausible floor. Cheap, and it
   would have saved this session twenty minutes.

3. **Baseline listening volume on this path: Windows 75 % + Spotify
   100 % → −31.1 dBFS mic-side** (mean over 39 s, spread −31.8…−30.2,
   single track on repeat). The Mac's protocol number was ~33 % output.
   Measured against the M6 target of −31…−33 dBFS; we sit at the loud
   edge of it. Two protocol notes learned the hard way: Spotify
   **advances to the next track** unless repeat-one is on, and per-song
   mastering moves the mic-side level by several dB (one swap moved it
   −31 → −38), so repeat-one is mandatory for anything per-track.

4. **The M6 pull estimator cannot run on this laptop as configured,
   and fails silently in a way that also poisons its own reference.**
   `emotion_music_dominance` measured **0.000 on every frame** with
   music at the correct target level. The numbers, both live:

   | signal | high-band share |
   |---|---|
   | speech, no music (39 s, `speech_ratio` 0.72) | mean 0.008, max 0.017 |
   | music at −31.1 dBFS, silent human (39 s) | mean 0.018, max 0.034 |
   | `RTR_MUSIC_DOMINANCE_LO` / `_HI` in force | 0.05 / 0.30 |

   Both distributions sit entirely below `LO`, so the ramp maps
   everything to m = 0. Consequences, from `engine.py:359-378`: pull
   samples require `m >= RTR_MUSIC_PULL_M_FLOOR` (0.25) and can
   therefore **never** be banked here — the primary M6 estimator is
   dead on this hardware. Worse, the `clean` test is
   `m <= RTR_MUSIC_BASELINE_M_MAX` (0.1), so every speech-over-music
   reading is classified as clean-speech and folded into the baseline
   the estimator measures pull *against*. Nothing reports either.
   The 2026-07-11 TV-night entry raised the ramp-calibration
   hypothesis for room-shaped Echo audio; this session says it holds on
   **laptop speakers too**, on this machine — so it is the ramp, not
   the geometry.

   *Proposal only, not applied (no in-session tuning).* The two
   distributions do separate — speech max 0.017 vs music mean 0.018 /
   max 0.034 — so a ramp of roughly `LO ≈ 0.018`, `HI ≈ 0.034` would
   put music at target level near m = 1 while leaving quiet-room speech
   silent. That is a two-point sketch, not a calibration: it wants a
   proper volume ladder (say 40/55/75/90 %, silent human) plus a
   speech-only run at each level to confirm speech never crosses `LO`,
   and a re-think of whether `m_max` 0.1 / `m_floor` 0.25 still divide
   the space sensibly once the knots move. **Until that lands, running
   the M6 part (c) protocol here would measure nothing and quietly
   corrupt the clean baseline.**

5. **A solo speaker reads `pair` on this mic — `main` reproduces the
   M7 overcount.** Over 39 s of continuous solo speech: bucket `solo` 8
   frames / `pair` 12. Frame detail: `headcount_raw_clusters` 2,
   `headcount_recent_raw_log2` 1.09–1.17, `headcount_smoothed_log2`
   1.03, `headcount_dispersion` **0.551**, `headcount_fragmentation`
   ~0.15, `headcount_crowd_weight` 0.0, confidence 0.57. One voice is
   splitting into two raw clusters, and the dispersion sits inside the
   `[0.5·threshold, threshold]` = [0.35, 0.70] ramp exactly as
   M7-PROPOSAL describes — this machine's scatter (0.551) is the same
   regime the proposal measured at ~0.60. `crowd_weight` 0.0 means the
   crowd path is not (yet) implicated; this is the plain solo→pair
   overcount, not the pool blowup. The M7 branch's dispersion-ramp
   recalibration — `ramp(dispersion, threshold, 1.3·threshold)` —
   targets precisely this, and its measured effect included
   "solo_mic pair→solo".

**What this session produced.** `data/track_signatures-lenovo.json`,
schema v3, correctly stamped
(`host JPad / Windows 11 / MicSource / Microphone Array on SoundWire D
/ 16000`) — the source-stamp work from `f07a2df` doing its job on the
first machine that needed it. One standalone signature banked: Taylor
Swift, "Welcome To New York (Taylor's Version)"
(`spotify:track:1hR8BSuEqPCCZfv93zzzz9`), valence −0.2333, arousal
0.3689, **refs 37**, `pull_refs 0` — the cold-start prior is real, the
pull half is empty for the reason in finding 4.

**Next, in order.** (a) Recalibrate the dominance ramp on this path
from a proper volume ladder; (b) re-run the M6 part (c) protocol only
afterwards; (c) do the headcount work on `milestone-7-stable-middle`,
not `main` — a solo founder reading `pair` will distort any mapping or
annotation captured here. Open question worth settling early: the M7
branch is the project's actual head state and `main` is behind it;
this laptop should probably not accumulate corpus on `main` at all.

**Instrumentation note for future sessions.** `/ws` replays up to 300
history frames on connect (`app.py:70`) before any live frame. Anything
sampling the socket must drain that replay first or it will silently
measure the *oldest* frames in the buffer — this cost real time here
before it was spotted.

## 2026-08-09 (evening) — M7 gate part (c) re-attempt, three-person (New York apartment): far-field placement breaks the middle; taps say pass, the continuous replay says otherwise — NO PASS CLAIMED

**Setup.** Founder + Mom + Dad, the trio the milestone has been waiting
for. Continuous dashboard run through the seven-phase ladder
(solo / solo-loud / pair-animated / trio / trio+music / silence /
goodbye-overlap), laptop Voice Memos recording the whole session — the
*same* capture method as the 07-15 Greg gate and the M6 Greg sessions.
`.env` at M7 defaults (cluster 0.70, min-cluster-frac 0.10, buffer 90 s,
min-interval 4.0, torch threads 2), **rescue OFF** (shipped default), mic
pinned to the built-in via `RTR_INPUT_DEVICE`, playback held inert for
phases 1–6 via `RTR_PLAYBACK_PLAYLISTS_PATH` pointed at an empty mapping
(`~/Documents/readtheroom/rtr-inert-playlists.json`) so the DJ could never
start a track while the controller still polled real Spotify state for the
phase-5 M6 check. 54 Good/Wrong taps banked
(`data/annotations/2026-08-09.jsonl`). Pre-flight clean: branch
`milestone-7-stable-middle`, 288 tests green, corpus reads back.

**The one thing that changed — the room.** This was the first gate in the
new NY apartment (founder just completed the move). Every prior headcount
validation (07-15 Greg, the M6 sessions) had speakers ~2 ft from a
centered laptop, couch or outside. Tonight the laptop sat **in a corner**
(reflective) and the three of us were at **varying far-field distances —
founder 2 ft, Mom 3 ft, Dad 8 ft.** That single change is the whole story
below.

**What the live taps showed (and why they mislead).** Sampled at the
54 tap moments, it looked like a pass: the trio read pair-to-4 (phase 4:
19/21 Good, buckets pair/3/4, `rescued_clusters` 0), phase 2 solo-loud
held ≤ pair with `crowd_weight` ≈ 0 (the sep_collapse regression stayed
dead), silence froze at pair with linear staleness and frozen
diagnostics, trio-over-music showed no phantom growth (dipped toward solo
under strict VAD, recovered). `rescued_clusters` was **0 on every tap all
night** — the shelved rescue confirmed inert. The lone blemish in the taps
was phase 3 (animated pair) briefly hitting **bucket 6, driven by
`crowd_weight` ≈ 0.20–0.23 with `rescued` 0** — i.e. the *crowd/density
path*, not the rescue, and materially more crowd-path engagement than
07-15's two-person night ever produced (that peaked 0.10). Encouraging on
its face.

**What the faithful replay showed (the unbiased record).**
`scripts/m7_replay_session.py` on the recording (real Silero VadGate →
ECAPA → estimator → smoother, headcount every 4 s; estimator constructor
defaults verified byte-for-byte equal to the live `.env` — cluster 0.70,
frac 0.10, buffer 90, so the harness is faithful):

- **rescue OFF (shipped):** `solo 450 / pair 71 / 3: 11` over 532 hops —
  **never above bucket 3**, `crowd_weight` 0.0 and `rescued` 0 on all 11
  above-pair hops. Solo on **85%** of hops.
- **rescue ON:** `solo 114 / pair 79 / 3:24 / 4:38 / 6:183 / 8:94` —
  bucket 6-or-8 on **277/532** hops, raw clusters climbing to **10**,
  `rescued` to **9**.

**The divergence, and its cause.** The live taps (raw clusters 1–3,
reading pair-4) and the continuous replay of the *same audio* (raw
over-segmenting to **10**, rescue-off collapsing that to mostly-solo) cannot
both describe one signal faithfully — and the reconciliation is the
placement. On 07-15 at 2 ft the identical Voice-Memos method replayed to
sane numbers (solo 126 / pair 110 / 3:45); tonight's corner + 8-ft-Dad
far-field regime shreds ECAPA embeddings into raw-10 scatter. Rescue-off's
min-mass floor then collapses that scatter to **solo** (severe undercount);
rescue-on counts the fragments into a phantom crowd. **The 54 taps were a
sparse, self-selected sample** — tapped "Good" when the number happened to
look right — so they over-report the good moments; the continuous replay is
the honest account of what the system did across the whole session. Where
they disagree, the continuous record wins. Note too that the live
phase-3 `crowd_weight`→6 does **not** reproduce in the rescue-off replay
(crowd stays 0, never above 3) — further evidence the recording and the
live feed diverged under far-field stress.

### Interpretation

1. **No pass claimed.** The milestone's centerpiece — the *stable middle*
   — did **not** hold continuously in this far-field setup. The system
   spent 85% of hops reading solo for a trio. The optimistic live
   impression was favorable tap-sampling, not stable behavior.
2. **But the "never a crowd" invariant HELD even here.** Rescue-off never
   exceeded bucket 3 across the entire hostile session. The shipped system
   failed **safe** — toward undercount, never toward a phantom crowd —
   exactly as doctrine intends ("undercounting beats phantom crowds").
   That robustness under conditions worse than anything M7 was validated
   against is the night's real positive.
3. **The shelve is bulletproof.** Rescue-on on this same audio explodes to
   bucket 6/8 on 277/532 hops (raw→10, rescued→9). Never flip
   `RTR_HEADCOUNT_RESCUE_ENABLED` on for consumer-mic audio.
4. **This is the far-field single-mic limit the charter already names**
   ("single-channel far-field counting stays hard… phone helps only via
   *placement*"). Dad at 8 ft in a corner is outside the ~2-3 ft regime
   every prior success used. No calibration constant fixes it — it is a
   placement/hardware property, not a tunable bug. Nothing was tuned.

### Takeaways / open questions

1. **Next step is a placement re-run, not a code change:** laptop centered
   in the room, all three within ~2–3 ft — the setup every prior headcount
   success used. If the middle holds at close range, M7 merges on that
   evidence. If it *still* collapses to solo at 2–3 ft, that is a deeper
   finding deserving its own investigation.
2. **Tap-sampling bias is a live-session hazard, now demonstrated.** The
   Good/Wrong taps disagreed with the continuous replay by a wide margin.
   A continuous frame log (not just tap-driven annotations) would let a
   live session self-audit without depending on a faithful recording —
   worth considering, though it touches capture/privacy
   (default-off, REQUIRES-REVIEW).
3. **Recording fidelity is placement-sensitive.** Voice Memos was a faithful
   proxy at 2 ft (07-15) but diverged from the live feed under far-field
   stress tonight. Any future offline recalibration asset must be captured
   at the same placement as the live run, and verified (levels/AGC) before
   its replay numbers are trusted.

**Assets.** Recording `m7-gate-2026-08-09-mom-dad-j.m4a` (+ 16 kHz mono
`m7-gate-2026-08-09.wav`) parked **outside** the repo in
`~/Documents/readtheroom/` (loose media in the tree isn't gitignored — do
not commit). Taps in `data/annotations/2026-08-09.jsonl`. Nothing pushed
to the milestone branch; merge still pending a clean close-range trio run
plus parts (e-live)/(f).

### Addendum — same night, close-range re-run + part (e): placement helps, the middle holds as pair-to-small-group (density-carried), part (e) passes

**Re-run, one variable changed.** Immediately re-ran the trio night with
the laptop **centered** and all three within **~2–3 ft, roughly
equidistant** — Dad now close instead of at 8 ft — everything else
identical (rescue off, inert mapping, Voice Memos recording,
`m7-gate-2026-08-09-closerange-mom-dad-j.m4a` + `.wav`, outside the repo).
Focused ladder: solo / pair-animated / trio (~10 min) / goodbye-overlap;
skipped music + silence (both passed far-field, not placement-sensitive).
51 taps appended to `data/annotations/2026-08-09.jsonl` (same-day file,
second group after a 102-min gap).

**Live production path — the trio read as a small group.** Through the
trio phase the engine read **bucket 3 or 4 on the clear majority of taps,
almost all Good** (3s at 11:39/14:14/15:36/16:35/17:30/19:49/20:43/21:42/
24:16/26:41/29:04, 4s at 14:59/19:17/21:11), with pair dips, two Wrong
bucket-6 blips (18:28/18:43, self-corrected) and a couple Wrong solos.
Far-field never came close to this. The founder's real-time read
("holding pair and 3 well") is borne out by the frames — with one
important mechanism caveat below.

**The middle is density-carried, not clustered — and that is charter-
compliant.** Many of those 3s are `raw_clusters` **1–2** with
`crowd_weight` **0.15–0.25**: the crowd/density path is producing the
small-group reading, because clean clustering **merges the three of us**
(plausibly family-similar timbre — the deliberate "similar voices merge"
trade). This is exactly what the approved charter states — *"the
crowd/density path carries the middle."* Working as designed.

**Faithful replay (config == live `.env`), close-range vs far-field,
rescue-off:**

| | solo | pair | 3 | 4 | max |
|---|---|---|---|---|---|
| far-field | 450 (85%) | 71 (13%) | 11 (2%) | — | 3 |
| close-range | 334 (74%) | 78 (17%) | 35 (8%) | 3 (1%) | **4** |

Placement measurably helped: solo 85%→74%, bucket-3 tripled, and honest
**crowd_weight ≈ 0** threes/fours appear (clean clustering resolving three
voices — far-field never did). Rescue-on on the same audio still explodes
(6/8 on 250/450 hops) — shelve reconfirmed again. **Note:** the replay's
above-pair hops concentrate in the first ~2.5 min (the natural overlapping
setup chatter); through the structured phases the *replay* reads mostly
solo/pair while the *live taps* read 3–4 — the taps-vs-replay divergence
recurs (the recording's crowd-path triggers differ from the live feed).
**Neither is clean ground truth; single-mic exact counting stays
unreliable — the charter's premise, reaffirmed.**

**What is robust across all four analyses tonight** (far/close × taps/
replay): (1) **never a crowd** — no bucket 8 anywhere rescue-off, replay
max 3 (far) / 4 (close), live only brief 6s; (2) the reading tracks
**active-talker density** — collapses toward solo when far-field or during
one-at-a-time talk, resolves pair-to-small-group when close + multi-party.
Exact-3 is not reliably achievable and, per the charter, not attempted.

**Verdict on part (c):** under the **founder-approved reworded charter**
("2–4 read as pair-to-small-group, never inflate into a crowd; the
crowd/density path carries the middle; exact resolution out of reach on a
consumer mic"), close-range **meets the bar** — placement was a real
factor, the middle holds as pair-to-small-group, never a crowd. Recorded
here as **defensible pass under the revised charter, not an exact-count
pass** (which was explicitly deferred).

**Part (e) — DONE tonight, PASS.** (e-diff): emotion path
(`emotion.py`/`music.py`) diff is **empty** on `milestone-7-stable-middle`
vs `main` — M7 touched only `config.py`, `engine.py` (2 lines, rescue
wiring), `headcount.py`, `state.py`; the M6 correction code is provably
untouched. (e-live): far-field phase-5 music taps show the M6 correction
engaging with **dominance 0.29–0.79, basis `pull` on every tap**, `refs`
accumulating 4→26, sane correction direction/magnitude, and correctly
**None** with no playback. M7 changed no emotion behavior, confirmed live.

**Remaining before merge:** only **part (f)** — the 30-min DJ sweep
confirming the new buckets (3, 6) drive `matched_cells` sanely. Founder
leaning merge; the git merge itself is a deliberate step, not taken here.
Nothing pushed to the branch.

## 2026-07-15 (12:29–12:53) — M7 gate part (c), two-person run: crowd-path fix validated, but the pair overcounts to 6 via the rescue — MILESTONE DOES NOT PASS

**Setup.** Founder + 1 friend (only two people available, so the trio
phases 4/5/7 — the milestone's centerpiece — could not run; this session
covers the phases that need ≤2 people: 1, 2, 3, 6). One continuous
dashboard run, `RTR_PLAYBACK_ENABLED=0` (no music the whole session),
built-in mic **pinned** via `RTR_INPUT_DEVICE=MacBook Pro Microphone`
(the system default was a SteelSeries Arctis headset — would have
captured the whole gate through a wireless gaming mic; caught and fixed
pre-flight). Quiet closed room, mic ~34%. Founder recorded raw audio
(voice memo) for the whole session per the standing founder ask. 24
taps (11 good / 13 wrong).

**Result: the crowd-path half of M7 is validated live; the milestone
fails on a different, milder overcount that M7 introduced/amplified.**

**What passed.**
- **Phase 2 (solo loud/animated):** held solo/pair, `crowd_weight` ~0
  throughout. This is the sep_collapse regression — pre-M7 this exact
  loud-animated-solo signature drove the crowd path to bucket 8. Dead.
- **Phase 6 (silence hold):** textbook. Bucket froze at its last value
  (4), raw/rescued/dispersion frozen identically every frame,
  speech_ratio 0, room floor −54 dBFS, staleness grew linearly
  (+2 s/hop). Silence-is-absence-of-evidence semantics intact (M7
  didn't touch that path).
- **The crowd path never engaged in ANY regime all session.**
  `crowd_weight` peaked at 0.10 and sat ~0 through loud, quiet, animated,
  and silent stretches. The M4/M7 sep_collapse fix holds.

**What failed — phase 3 (pair animated), the headline test.** Two people
read **3→4→6**, peaking at bucket 6 (12:44:52–12:45:11) — above the
"anything over 4 fails" line. The driver is NOT the crowd path
(`crowd_weight` ~0 on every one of these frames); it is the **M7
distinct-voice rescue promoting this mic's quiet-voice fragments to
counted people.** The rescued count tracks the raw overcount almost 1:1:

| time  | verdict | bucket | raw | rescued | crowd | note |
|---|---|---|---|---|---|---|
| 12:40:19 | good  | 4 | 3 | 0 | 0.07 | animated, one-over |
| 12:42:21 | wrong | 4 | 5 | 4 | 0.10 | rescue firing hard |
| 12:44:28 | wrong | 4 | **8** | **7** | 0.01 | two people → raw 8 |
| 12:44:52 | wrong | **6** | 6 | 4 | 0.01 | peak overcount |
| 12:46:53 | good  | pair | 1 | 0 | 0.03 | brief tight-cluster moment |
| 12:52:26 | wrong | 4 | 4 | 3 | 0.00 | still elevated at wrap |

**Mechanism, confirmed live.** Dispersion sat 0.50–0.62 all night — this
built-in mic's same-voice scatter (the M3 finding, unchanged). Anything
that widens that scatter fragments one voice into extra raw clusters, and
the rescue (margin 0.80) then counts the fragments as distinct low-airtime
voices. Two widening factors observed directly:
1. **Quiet speech fragments worse than loud** (M3's monotone-scatter
   effect). Counterintuitively, going *calmer* drove the count UP
   (quiet pair → 6), not down; loud animated pulled it back toward 3–4
   but never to pair once the 90 s buffer had filled with fragments.
2. **Founder-observed confound:** leaning toward the laptop to type to
   Claude changes the founder's voice geometry mid-conversation → same
   voice at a new distance/angle reads as a new cluster. Partly a
   testing artifact (nobody types to the DJ at a real party), but it
   demonstrates the underlying distance-sensitivity cleanly.

**Assessment.** M7 shipped two things: the sep_collapse/dispersion-ramp
fix (crowd path) — **validated, keep it** — and the distinct-voice rescue
+ 3/6 ladder rungs. On this acoustic setup the rescue converts the
pre-existing quiet-voice fragmentation into a bucket-3–6 overcount for a
mere pair, and the new rungs give it somewhere to land. The "stable
middle" is not stable here: a two-person conversation swung across
pair/3/4/6 depending on vocal dynamics and posture.

**Offline resolution (same day, on the Mac).** The pre-scoped escalation
(recalibrate `rescue_margin`, or gate the rescue on loudness) was
investigated against the recording and **both were ruled out by
measurement**, so the rescue is shelved instead. Instrumenting the real
rescue path on the failure window (`scratchpad/rescue_diag.py`, raw
non-normalized audio so `loudness_dbfs` stays truthful — the recording's
levels match the live session's within ~1 dB, and the recording is NOT
AGC-flattened, so offline thresholds transfer to live) measured the
rescued clusters' centroid distances: **span 0.800–1.001, median 0.841,
p75 0.889.** One person's own scatter lands across the entire
distinct-voice distance range, so:
1. **Raising `rescue_margin` cannot work** — no threshold separates
   same-speaker fragments (0.80–1.00) from real distinct voices (~0.9);
   they occupy the same range.
2. **Loudness-gating alone is insufficient** — over-rescue occurred at
   −18 dBFS (loud, super-animated: raw 9 / rescued 8) as well as at
   −40 dBFS (quiet: raw 6 / rescued 5).

**Decision (founder-approved): shelve the distinct-voice rescue behind a
default-off flag** (`RTR_HEADCOUNT_RESCUE_ENABLED=0`), ship the validated
sep_collapse/crowd-path fix, and reframe M7's charter to the coarser
honest claim (2–4 read as pair-to-small-group, never a crowd — see
`docs/M7-CHARTER-REVISION.md`). Rationale in full: exact speaker counting
from short-segment embeddings on a consumer mic is unreliable past ~2
because same-/cross-speaker distances overlap — a hardware+method
property, not a tunable bug. This serves the founder constraint (laptop
*or phone* mic, no external-mic dependence); a phone helps only via
placement, not by closing the overlap. **Validation (faithful engine
replay — real Silero VadGate, engine-matched 5 s window / 2 s hop / 4 s
headcount cadence; a first quick check with the harness energy mask
overstated both directions and is superseded):** rescue ON reproduces
the live failure on the full session — buckets 4/6/8 on 137/281 hops;
rescue OFF (the shipped default) reads **solo 126 / pair 110 /
bucket-3 45, never above 3**, crowd_weight ≈ 0 on every hop. The
residual one-over 3 (~16% of hops) is same-voice scatter occasionally
splitting the pair into three raw clusters — inside the revised
charter's bar (pair-to-small-group, never a crowd). 288 tests green
(rescue mechanics retained under `rescue_enabled=True` fixtures for a
future lower-scatter mic; a new regression pins the default decline).
Methodology caveat, recorded for honesty: the rescued-centroid distance
span (0.80–1.00) was measured with energy-mask segments, which can
include non-speech; treat the exact span as approximate. The
conclusion does not rest on it — the live session's own tapped frames
(real VAD) show the rescue promoting 1–7 phantom clusters on a
two-person room, 10 of 14 founder-labeled wrong.

**Remaining:** the trio phases (4/5/7) still need a scheduled 3-person
night to finish part (c) — but now to verify the trio reads
pair/small-group and does NOT inflate (per the revised charter), not that
it counts exactly 3. External-mic/placement direction reinforced again:
the whole failure rides on this mic's 0.5–0.6 same-voice scatter.

**Recording.** Founder's voice memo (friend = Greg, founder = Jordan),
24.4 min, covers 12:29–12:53 (start wall-clock ~12:29:26 so frames
align). Parked outside the repo next to the pool recording:
`~/Documents/readtheroom/m7-gate-2026-07-15-greg-jordan.m4a` +
`m7-gate-2026-07-15.wav` (16 kHz mono, converted and verified — do NOT
commit; the loose m4a was moved out of the working tree because it
isn't gitignored there). It was the evidence base for the shelve
decision above (the centroid-distance measurement and the rescue-off
validation replay) and stays as the regression asset for the day the
rescue is re-enabled on a lower-scatter mic.

## 2026-07-12 (afternoon) — M7 gate parts 0/(a)/(b)/(d)/(e-diff): offline parts pass; part (d) needed a harness fix

**Setup.** Mac, `milestone-7-stable-middle` at ec2aa76, defaults for all
M7 knobs (rescue margin 0.80; `MIN_INTERVAL_S=4.0` is the standing
pre-approved Mac fallback, not an M7 override). Corpus repo cloned to
the Mac for the first time (previously synced by hand?); both sides
checksum-identical, `tuning_report.py` reads 235 records back cleanly.

**Parts 0/(a)/(b): pass.** 287 tests green; bench `--fallback` headcount
contended p95 1.04 s (< 1.37), emotion overall p95 1.09 s (< 1.2) — rows
in the README table. Part (e) diff half verified: `git diff
main..milestone-7-stable-middle -- src/sensing/emotion.py
src/sensing/music.py` is empty; the only engine change threads
`rescue_margin` into the estimator constructor.

**Part (d) — pool replay: PASS, with one real finding about the harness,
not the product.** First run of `replay-wav` against real audio (the PC
validated against the TTS pool *proxy*; the recording lives on the Mac —
rescued from `~/.Trash`, now parked at
`Documents/readtheroom/UofA Pool RTR Test M3 copy.m4a` + `pool.wav`).
As shipped, the replay produced **zero hops**: the energy mask's
3.0×-floor threshold with no hangover left no contiguous active run ≥
`speech_segments`' 0.75 s min-run, so no embeddings ever reached the
estimator. On fan-dominated audio the adaptive floor (p20 of chunk RMS
≈ the fan level) makes 3× *under*-inclusive — the docstring's stated
intent is over-inclusion.

Fixed harness-side (product code untouched): 1.25× floor + 0.6 s
gap-closing as a VAD-hangover stand-in. Mask sensitivity sweep, full
replay per variant (true N=7, 3:22):

| mask | active frac | raw mode | peak crowd_weight | peak bucket | escalates past raw? |
|---|---|---|---|---|---|
| 2.0× + 0.4 s | 0.33 | 3 | 0.10 | 4 | no |
| 1.5× + 0.4 s | 0.51 | 4 | 0.10 | 4 | no |
| 1.25× + 0.6 s (new default) | 0.79 | 5 | 0.19 | **6** | **yes** |
| 1.05× + 1.0 s (≈ live VAD regime) | 0.99 | 6 | 0.22 | **8** | **yes** |

The checkpoint judges the over-inclusive regime — the live 2026-07-06
failure had the real VAD certifying fan+speech nearly continuously —
and there the blend escalates ordinally: crowd_weight rises from 0 to
~0.2 and the bucket climbs past the raw cluster count (6 vs raw 5;
8 vs raw 6 at the live-like mask). The babble path survived the
sep-collapse fix. Caveat, stated plainly: escalation strength is
monotone in mask inclusiveness, and the conservative masks show none —
the pass rests on the live-like regime being the right model, which the
07-06 session's near-continuous VAD certification supports. Under M7
the escalation is also *graded* (bucket 6–8, cw ≤ 0.22) rather than the
old phantom-16 blowup — consistent with the recalibrated dispersion
ramp only firing past the clustering threshold.

**Pending:** part (c) ladder night (founder + 2–3 friends, ~1 h, record
raw audio), part (e) phase-5 live half, part (f) 30-min DJ sweep.

## 2026-07-11 (TV night, 22:15–23:28) — first deliberate media-audio session

**Setup.** Solo founder watching TV; AC on low; music playing from the
Echo Show across the room (Spotify Connect device pinned via
`RTR_PLAYBACK_DEVICE_NAME` — a config change, nothing else needed);
DJ inert (empty mapping); laptop initially across the room, moved to
the seating area mid-session after the reach finding below. 23 taps
(16 good / 7 wrong). Media audio has flowed into the readings
"by design-default" since M3 with one informal observation — this is
the first deliberate session.

**Findings.**

1. **The multi-source room compressed VAD reach from ~15 ft to ~2 ft.**
   Measured live: the ambient bed (AC + TV + room-shaped music) ran
   −35…−26 dBFS at the mic, mean −31 — the same level as the founder's
   voice at conversational distance (−25…−30), vs the −44…−54
   quiet-room floor. A voice arriving room-attenuated into a bed at
   voice level has no headroom, and the strict playback-mode VAD
   threshold (active — the Echo music is tracked) raises the bar
   further. Placement is the lever: mic near the voices, sources far —
   the Echo geometry principle, mirror-imaged. Third consecutive
   data point (M3 root-cause, pool, tonight) saying **external mic**;
   should happen before M7's multi-person gate night, which needs
   reach.
2. **TV reads as people and as mood, as predicted.** Buckets pair/4
   during solo viewing (the cast, counted), speech_ratio up to 0.83
   from dialogue, mood tracking scene tone (chill/flat with excited
   blips). Wrong-call taps mark the worst of it (e.g. 23:10 bucket 4,
   solo room). The presence gate saw an "occupied" room all night —
   true here (founder present), but TV-only occupancy would fool it:
   noted as a limitation the current signals cannot distinguish.
3. **Room-shaped Echo music never registered spectral dominance**
   (`emotion_music_dominance` 0 on every tap; correction basis None all
   night). Two readings, both plausible and worth separating next
   session: the far-field music was simply quiet at the mic (good news
   for the envelope requirement — the geometry works), and/or the
   dominance ramp is calibrated to laptop-speaker spectra and
   under-responds to room-shaped music (would leave pulls uncorrected
   at higher Echo volumes). A short Echo volume ladder decides which.

**Corpus impact:** the 7 wrong-calls are the first labeled
TV-contamination frames — the seed set for any future media-vs-room
discrimination work (alongside the M6 cold-start and envelope entries
as M8 candidate scope).

## 2026-07-11 (night) — founder requirement: the M6 operating envelope, and the external-speaker direction

**Requirement (founder-stated):** music-aware emotion must work at
listening volumes well above the gate's ~33% baseline — target at least
~66% on the current setup. Stated durably, since volume sliders don't
transfer across devices: **the correction must hold while music
approaches voice level at the mic** (voices measure −25…−30 dBFS on
this hardware; 33% music reads −31…−33 — voice wins comfortably; the
only measured hard failure is ~90% / −22 dBFS, where nothing certifies
— the M5 limit cycle). The 33–90% band is unmapped. Expected
degradation order, to be verified by a volume-ladder measurement
(monotone over a pull-measured track at 33/50/66/80%, taps per step):
(1) stored pull signatures under-correct (measured at one volume;
dominance scaling compensates only if the pull-vs-dominance
relationship extrapolates — measure it), (2) strict-VAD certification
thins, (3) blindness. Likely design successor: volume/dominance-aware
pull correction — regress pull against dominance from the samples the
estimator already banks, instead of a flat per-track mean. Pairs
naturally with the cold-start seam (entry below) as M8 material.

**External-speaker direction (same conversation):** the current
geometry is worst-case by construction — the MacBook's speakers sit
inches from its own mic, so music is heard near-field and voices
room-attenuated. Playing via a Spotify Connect device across the room
(the Echo Show is on the account's device list) inverts the geometry:
voice near-field, music room-shaped. Plausibly worth more than any
software fix, matches the real deployment (nobody parties off laptop
speakers), and is a pure config change (`RTR_PLAYBACK_DEVICE_NAME`) —
the M4 playback path is device-agnostic. Caveats when tried: pull
signatures are implicitly per-acoustic-setup (they re-converge as refs
accumulate, but first-session corrections will be approximate), and
the volume ladder should be re-run in the new geometry.

## 2026-07-11 (late evening) — post-merge demo: the cold-start seam, field-observed

Founder demo after the merge, continuous high-energy playlist, inert
mapping. What worked and what didn't, in one sequence (three banked
frames confirm it): monotone over a **pull-measured** track read flat at
dominance 1.0 (21:06:30, basis `pull`); deliberate animation read
excited (21:06:58); then the **next** track arrived with `basis: None`
(21:07:15) — no pull signature, not even the cold-start prior engaged
yet — and the monotone could no longer bring the reading back down
until a crossfade gap let the voice read true (dominance → 0) and the
EMA walked home to the flat quadrant.

Root cause, by design: pull signatures are per-track, and building one
needs a clean-speech baseline no older than
`RTR_MUSIC_BASELINE_MAX_AGE_S` (300 s). Under continuously crossfading
playback there is never a no-music speech window, so the baseline ages
out and every unmeasured track stays at cold start indefinitely — 4 of
52 known tracks have pull refs after the gate day. **M6's residual
limitation: correction quality is gated on per-track measurement
opportunities that continuous playback structurally denies.**

Mitigation candidates for a future milestone (not tuned in-session):
opportunistic baseline harvesting during low-dominance windows — the
crossfade gaps the founder watched read correctly are exactly the
moments to bank near-clean speech samples; a genre-level or global mean
pull as the cold-start prior instead of none; per-track signatures do
accumulate across sessions, so a stable playlist rotation self-heals
over time — new music will always cold-start.

**Context.** The PC's iteration (`0e83099`) replaced the failed
standalone-signature estimator with a **pull estimator**: measure the
speech-over-music interaction directly, as monotone-speech readings over
the track against a fresh no-music baseline, per track. Re-run per the
revised part (c) protocol (same room, same track `…5ynNMdW7`, same
volume, inert mapping): (b) 277 tests green, then phases 20:42–20:58.

**The pull warm-up measured what the record's own signature couldn't:**
pull V **0.51** / A **0.38** from 22 samples, vs the standalone
signature's V 0.08 / A 0.32 — the 6× valence interaction from the
afternoon's failure analysis, now captured by the estimator itself.

| run | ΔV | ΔA | phase-2 mood |
|---|---|---|---|
| 2026-07-11 baseline (no fix) | +0.26 | +0.39 | chill, every tap |
| standalone estimator (failed gate) | +0.33 | +0.27 | chill, every tap |
| **pull estimator (this run)** | **−0.06** | **+0.07** | **flat, every tap** |

**Part (c): PASS.** Both axes under 0.2 with margin (P1 mean
V −0.078 / A −0.423 over 7 taps; P2 mean V −0.140 / A −0.353 over 8,
basis `pull` on every frame, corrections tracking dominance 0.37–0.94).
The monotone finally reads as a monotone with the record playing.
Valence lands slightly negative — mild over-correction, well inside
target; noted for β fine-tuning if it ever drifts further.

**Part (d): PASS, redone properly.** First attempt banked one tap (the
founder was mid-story); redone 20:55–20:58 with 11: mean V +0.109 /
A **+0.533**, moods excited/tense, confidence 0.84–0.99, **arousal
separation from monotone-over-music +0.89** — all with pull corrections
actively applied (cV up to 0.47 at dominance 0.83). Shift-not-mute
holds with the strongest margin yet measured.

**Gate verdict: M6 PASSES** — (a)/(e)/(f) from the afternoon run stand
as regression bars (bench row in README; anchor persistence; 30-min
sweep), (b) and (c) re-ran green post-iteration, (d) re-verified the
trade-off under the new estimator. The emotion layer hears the room
through the record: the DJ's feedback loop no longer flatters itself.

## 2026-07-11 (afternoon) — M6 gate: five parts pass, part (c) fails honestly

**Gate context** (`docs/M6-TEST-PLAN.md`, Mac, quiet apartment): (a)
bench p95 1.04 s / 1.09 s — reference taps didn't move the contended
profile; (b) 270 tests green; (d) positive control PASS; (e) anchor
persistence PASS; (f) 30-min live sweep PASS. **(c) — the milestone's
reason to exist — FAILED: ΔV +0.325 / ΔA +0.274 against a < 0.2 target
(baseline +0.26 / +0.39).** Per protocol, no in-session tuning; the
numbers below are the calibration record the PC asked for.

**Part (c) detail.** Warm-up fingerprinted the phase track
(`…5ynNMdW7`) at V +0.15 / A +0.36 from 44 reference taps (redone once:
the AC ran during the first attempt's opening minute — signature wiped,
room corrected, clean re-run). Flat-reading phases 15:46:22–15:49:41
(no music, mean V −0.125 / A −0.606 — replicates yesterday's baseline
almost exactly) and 15:49:55–15:53:05 (same track, same delivery, mean
V +0.200 / A −0.332). The machinery all worked as designed: the
"hearing through music" chip showed, dominance tracked voice-vs-music
competition faithfully (0.50→1.0 as the monotone lost to the record;
0.17–0.33 once animated speech won), corrections scaled with it
(corrA up to 0.37 ≈ the full signature at dominance 1).

**Why it still failed — the estimator, not the knob.** The correction
subtracts the record's *standalone* signature scaled by dominance. But
the measured valence push on mixed speech (+0.33) is ~4× the record's
own valence signature (+0.09…0.15), while the arousal push (~0.5 raw)
is ~1.5× its signature. Cancelling arousal needs β≈1.5–2; cancelling
valence needs β≈4, which would over-correct arousal into the floor. **A
single scalar β on the standalone signature cannot satisfy both axes:
the model's valence read of speech-over-music is super-additive — it
hears flat speech + mildly-positive music as "chill" beyond what the
music alone carries.** Candidate directions for the PC: per-axis β
(cheap, calibratable from this session's numbers); or estimate the
pull from mixed windows rather than music-only windows (the reference
architecture already exists; a "contaminated-speech tap" during the
warm-up would measure the interaction directly).

**Part (d) — the fix doesn't mute the room.** Same track still playing,
genuinely animated talking: mean V +0.043 / A +0.352, moods
excited/tense, arousal separation from the monotone-over-music phase
**+0.68**, confidence 0.91–0.97. Shift-not-mute holds live; whatever
part (c)'s next iteration does, part (d)'s bar is set.

**Part (e) — anchor persistence, decisive evidence.** Quiet re-seed
saved `advisory_anchor.json` at −45.3 dBFS (a mid-seed notification
chime didn't distort it — 60 s EMA re-converged). Loud-first
mid-playback start: banner rose ~10 hops in while the live floor sat at
−19.9 against −21 loudness — a zero-to-negative live gap; only the
restored anchor (24 dB gap) could have judged it. Anchor deleted:
same session shape stayed dark for 45 s (fallback as documented).

**Part (f) — 30-min normal-evening sweep (16:05–16:35), all green:**
15 tracks fingerprinted (refs 1–77, signatures plausibly ranked from
A +0.62 bangers to A −0.52 ballads); corrected readings fed non-guard
recommendation cells; 6 played_throughs all occupied (5 fresh, 1
tap-rescued in a quiet stretch — sensible); zero advisory frames at
normal volume; 22 controller selections; report reads the full corpus
back cleanly (160 annotations / 81 overrides, presence gate math
coherent).

Protocol notes: the AC-contamination restart above is the third
time-of-day hazard this room has taught us (AC onset 07-06, AC
steady-state 07-10, AC-in-warm-up today); the test plan's checkpoint
text mentions a "reference tap" log line that doesn't exist — the
signatures file is the real evidence (doc nit for the PC).

**Gate verdict: NOT passed — (c) is the milestone.** Branch stays
unmerged; the calibration record above goes back to the PC for the β/
estimator iteration, then (c) re-runs on the Mac. Parts (d), (e), (f)
established regression bars the iteration must not break.

## 2026-07-11 — M5 gate day (apartment, afternoon): part (f) flat-affect measurement + the part (e) advisory bug

**Gate context.** M5 gated per `docs/M5-TEST-PLAN.md` on the Mac: parts
(a)–(d) passed as written (bench p95 1.02 s/1.07 s; 243 tests; the retro
filter flagged exactly the six named empty-room lines and spared the four
known-real completions, corpus byte-identical; live presence round-trip
produced fresh/absent/tap stamps in schema v2, honored un-recomputed by
the report). Two live findings worth the record:

**Part (e) found a real design bug in the new advisory.** As shipped, the
advisory compared playback loudness against the live rolling noise floor
— but that floor deliberately absorbs sustained sound including our own
playback (M3 semantics: "fan/HVAC/music"), so the gap self-erases within
one EMA tau. Observed live: lofi at 90% output read −28 dBFS against a
music-contaminated floor of −36 (8 dB < the 10 dB threshold, banner never
rose), with the floor visibly chasing the ramp in the frame log; replayed
against the 07-10 limit cycle, the banner would have blanked ~60 s into
the 4-minute incident the feature exists to catch. Fixed on the branch
(`308f9e9`): the advisory now anchors on the floor from playback-inactive
frames. Re-gated live: banner rose at ~13 dB over anchor while the live
floor sat 10 dB closer, held through the chase, cleared within a few hops
of certified speech at 60% volume. Part (e) passed post-fix; three new
tests encode the failure signature.

**Part (f): vocal music drags certified-speech emotion, decisively.**
Protocol: one known solo occupant, quiet room, same neutral text read in
a deliberately flat monotone for two 3-minute phases — phase 1 no music
(14:42:48–14:46:01), phase 2 over RTR · Pop · high at normal volume
(music mic-side ≈ −31…−33 dBFS; 14:46:20–14:49:16). Inert playlist
mapping so the DJ couldn't interfere (it bootstrapped a track off the
monotone reading on the first attempt — aborted, restarted defanged).
Speech stayed certified throughout both phases (speech_ratio 0.68–0.88).

| phase | taps | mean valence | mean arousal | mood on every tap |
|---|---|---|---|---|
| 1. flat reading, no music | 6 | **−0.135** | **−0.541** | flat |
| 2. same reading, vocal pop | 5 | **+0.129** | **−0.150** | chill |

Identical delivery, identical text: **ΔV +0.26, ΔA +0.39, and the mood
quadrant flipped on every single tap** (flat → chill, both axes pulled
toward the songs' excited quadrant). Emotion confidence stayed high
(0.6–0.97), so the contamination arrives with conviction, not hedged.

**Verdict:** the M5 proposal set ≥ 0.2 pull toward the song's quadrant
during certified speech as the threshold that reopens the ML
music-detection build decision. Both axes clear it — valence by 0.06,
arousal by 0.19 — at normal listening volume, in the easiest possible
room. The deferral does not survive its own test: music-aware emotion
(source separation, lyric/vocal discounting, or an ML music gate) should
be scoped as a first-class M6 candidate. Until then, mood readings while
vocal music plays should be treated as blended room+song signal — the
07-06 informal observation is now a measured effect.

## 2026-07-10 — Trio free-form DJ evening: indoor, porch, silent room (non-gating)

**Setup.** Followed the part (d) gate the same evening. One dashboard run
with the real playlist mapping (11 cells), founder + 2 friends, laptop
carried between rooms. Segments (wall-clock): **indoor trio DJ**
20:16:49–20:45:53; **porch 1 (trio, outdoor)** 20:55:54–21:17:16;
**silent living room (laptop alone, music playing)** 21:17:16–21:34:47;
**porch 2 (trio, outdoor)** 21:34:47–21:48:20; **full volume (output
93%) indoor** 21:48:20–22:08:12, **then outdoor** 22:08:12–22:27:23;
**empty room, AC on, charging** 22:27:23–23:02:07; **trio goodbye**
23:02:07–~23:10; **solo close-out (calming classical)** to shutdown
~23:14. First-ever data for: three real voices, outdoor acoustics, and
full-volume playback. 83 annotation frames and 41 override-log lines on
the day (both files also carry the part (d) gate phases).

**Observations.**

1. **Trio undercount is systematic — the first real multi-voice test of
   the 0.70 threshold.** Across indoor and both porch segments, the
   bucket read solo or pair for essentially the entire trio
   conversation (raw_clusters 1–4, crowd_weight ≈ 0); it touched 4 only
   twice, briefly, in porch 2. The founder deliberately tapped **Wrong
   call** on undercount frames (e.g. 21:10:28 `solo` during three-way
   porch chat) — first session where wrong-verdicts mark headcount
   ground truth. Consistent with the known similar-voices-merge
   trade-off of the 0.70 threshold plus intermittent per-speaker
   airtime; the opposite failure direction from the crowd-path
   overcounts (pool `16`, tonight's phase-2b `8`). The estimator
   currently has no stable middle: animated pairs can overcount, real
   trios undercount.
2. **Outdoor acoustics are friendly, not hostile.** Porch speech
   certified at speech_ratio up to 0.92 at −25…−30 dBFS — full VAD
   reach, no fan-masking, none of the pool session's reverb pathology.
   Open air (no reflections, low noise floor) looks like an easier
   regime than either the pool or a music-filled room. Mood tracked
   plausibly throughout: excited porch chatter early, flat/chill as the
   evening wound down, honest `None` in silence.
3. **`played_through` weak positives are banked by empty rooms.** Music
   kept playing while everyone sat outside (by design — silence is
   absence of evidence), and tracks that completed logged
   played_through "weak positive" lines with nobody present to veto:
   Thriller at 20:44:53, Just the Way You Are + Just In Time in the
   silent-living-room segment. **An empty room can't veto, so these are
   mislabeled approvals.** Before M5 learns from the override corpus,
   played_through lines need a presence gate (e.g. require speech
   evidence / low headcount staleness within the track's window) — or
   the corpus rewards whatever plays to an empty room.
4. **DJ mechanics round-tripped under real group use:** 6 manual picks
   honored (including genre pivots Hip-Hop→Jazz→Lofi as the group
   mellowed), 3 wrong_vibe vetoes each followed by a different-pool
   pick, boundary-only transitions, played_through only on real
   completions while occupied. The `guard/uncertain-regime` cell
   appeared at low headcount confidence — guards holding rather than
   guessing.

5. **Full volume revealed the gate's over-suppression limit — and a
   self-correcting cascade.** At 93% output the music read −22 dBFS at
   the mic, *louder than the participants' voices* (−25…−30 all night),
   and `speech_ratio` pinned to 0: the strict `vad_playback_threshold`
   that rejected sung vocals in part (d) phase 5 now rejected everyone.
   The cascade, all from the logs: blind system → guard recommendations
   → nothing selected/queued (last selection 22:06:07) → track completed
   into silence at 22:12:00 → **silence flipped `playback_active` off,
   the VAD reverted to its normal threshold, speech certified within
   ~30 s** (sr 0.33 by 22:12:28) → real recommendation fired →
   controller bootstrapped 'April Showers' at 22:13:13. No crash, no
   intervention — but at volumes where music out-shouts the room the
   system is a limit cycle (music blinds → starves → silence heals →
   repeats), not a DJ. Founder banked Wrong-call taps during the blind
   window (22:11:46, 22:12:01: stale 200+ s, sr 0, −22 dBFS) and Good
   taps on recovery — a clean before/after pair. **Operating envelope
   finding: voices must out-read music at the mic; ~60–70% output on
   this hardware.** After recovery, speech certified at 0.6–0.8 over
   playback for the rest of the segment.
6. **AC-on empty room: no phantom growth.** The deliberate AC phase the
   2026-07-06 notes asked for, opportunistically: 35 min of AC broadband
   + playback, nobody home. The one banked frame (22:59:06) shows the
   bucket holding stale (pair, 84 s), raw_clusters frozen, sr 0 — the
   contamination gate held against AC + music together. The 07-06 blip
   suspect (AC *onset* during active estimation) remains untested; this
   covers steady-state AC under playback.
7. **Participant-validated emotion accuracy.** All three participants —
   the first group to watch it live, and the first informal validation
   not done by the founder alone — reported being genuinely impressed by
   how accurately the valence/arousal readings tracked the room across
   the evening. The frame record agrees: excited through the animated
   porch conversation, chill/flat as the night wound down, a tense blip
   or two, and honest `None` whenever the room went quiet. Still
   informal (no per-frame verdicts on mood specifically, and the earlier
   phases-4/6 excitement confound stands), but the strongest
   multi-person endorsement of the emotion layer to date.
8. **The goodbye produced the night's most accurate group read.** Three
   people talking animatedly at 23:02 finally drove the bucket to 4 —
   the nearest bucket to a true 3 after an evening of solo/pair
   undercounts (suggesting simultaneous/overlapping speech, not just
   more speech, is what separates the clusters). When the friends left
   and calming classical took over, the gate certified nothing and the
   bucket froze at 4 with growing staleness — observed live by the
   founder as "still says 4 even though it's just me": correct hold
   semantics, informally the bookend of phase 1's held `pair`.

Session ended ~23:14 (dashboard stopped; Spotify kept playing the
close-out classical — the provider owning playback across shutdown, as
designed). `tuning_report.py` read the full corpus back cleanly: 113
annotations (104 good / 9 wrong) and 60 override records (4 skip,
10 wrong_vibe, 16 manual, 30 played_through) across all sessions, no
boundary adjustments suggested. Segment detail lives in
`data/annotations/2026-07-10.jsonl` and `data/overrides/2026-07-10.jsonl`
(timeline timestamps above segment the files cleanly).

## 2026-07-10 — M4 gate part (d) phases 2–6: contamination protocol (apartment, evening)

**Setup.** Two known participants (founder + 1 friend) for phases 2–3;
**correction, learned post-session: a third participant was present from
phase 4 onward** (arrival not caught on the phase clock; speech
participation in phases 4/6 unconfirmed — ground truth for those phases
is 2–3 speakers, not a clean pair). Same closed quiet apartment room as
phase 1, AC/fans off, mic input 34%. One continuous
dashboard run (started 19:40) with playback **enabled** but pointed at an
empty playlist mapping via `RTR_PLAYBACK_PLAYLISTS_PATH` — the controller
polls Spotify honestly (so `playback_active` tags evidence and the
stricter `vad_playback_threshold` engages) but every genre pool is
unmapped, so the DJ can never start or swap a track ("silence beats wrong
guess" doing measurement duty). Phase music was started by hand in
Spotify: instrumental = RTR · Lofi Beats · low, vocal = RTR · Pop · high,
volume set once at phase 3 and untouched through phase 6 (mic-side it
read −35…−45 dBFS — results are conditional on this moderate volume).
2-min quiet re-seed 19:41:57–19:43:57 preceded phase 2 (noise floor is a
60 s in-memory EMA; phase 1 ran in an earlier process — see entry below).
24 frames banked via taps.

Phase windows: 2 = 19:44:09–19:49:35 (solo half → both from 19:46:51);
3 = 19:49:35–19:55:00; 4 = 19:55:00–20:00:09; 5 = 20:00:09–20:05:33;
6 = 20:05:33–20:10:33.

Representative frames (full set in `data/annotations/2026-07-10.jsonl`):

| phase | frames | bucket range | raw | crowd_wt | frag | speech_ratio | dBFS | playback_active |
|---|---|---|---|---|---|---|---|---|
| 2a solo speech | 2 | solo→pair | 1 | 0.15–0.17 | 0–0.11 | 0.83–0.85 | −27 | false |
| 2b pair speech | 2 | pair→**8** | 3 | 0.26–0.27 | 0.23–0.32 | 0.95 | −25…−30 | false |
| 3 instr, silent | 6 | held 4 (stale 40→298 s) | frozen | 0 | frozen | **0.000–0.002** | −38…−45 | **true** |
| 4 instr + speech | 6 | solo/pair (one 4-blip) | 1–2 | 0–0.28 | 0.59–0.89 | 0.69–0.92 | −26…−35 | **true** |
| 5 vocal, silent | 4 | held pair (stale 30→298 s) | frozen | 0 | frozen | **0.000–0.003** | −36…−44 | **true** |
| 6 vocal + speech | 4 | solo/pair | 1–2 | 0–0.23 | 0.64–1.0 | 0.74–0.91 | −25…−31 | **true** |

**Findings.**

1. **The v1 contamination gate passed its hardest test.** Phase 5 — vocal
   music (Pop with sung vocals), silent room — certified essentially zero
   speech for 5 straight minutes (`speech_ratio` ≤ 0.003), so the
   headcount received no submissions (honest staleness growth to 298 s),
   the bucket held, and the mood went stale rather than absorbing the
   song. Zero phantom clusters, zero bucket creep. Per protocol, the
   `RTR_VAD_PLAYBACK_THRESHOLD=0.85` repeat was **not** run — no phantom
   growth to knock down. Same result in phase 3 (instrumental).
2. **Speech stayed certified under both music types.** Phases 4/6:
   speech_ratio 0.69–0.92 while music played, no phantom growth, and
   phase-6-vs-4 drift ≈ none (vocal penalty on headcount: not observed
   at this volume). `playback_active: true` on every music-phase frame.
   Caveat per the setup correction: true occupancy in 4/6 was 3, so if
   the third participant was talking, the solo/pair buckets are an
   **undercount** (consistent with the known similar-voices-merge
   trade-off at threshold 0.70) rather than a clean pair match — the
   no-phantom-growth conclusion stands either way, the accuracy claim
   doesn't.
3. **The night's real overcount came from the clean baseline.** Phase 2b —
   two animated people, NO music — hit bucket 8 (raw_clusters 3,
   crowd_weight 0.27, speech_ratio 0.95): the crowd/babble path engaging
   on excited pair conversation in a quiet room, a small-magnitude cousin
   of the pool session's pair→16. In a quiet apartment at moderate music
   volume, **the headcount's enemy is animated conversation, not
   playback**. The known crowd-regime misfire (separation_score=0 →
   sep_collapse=1) remains the suspect.
4. **Fragmentation runs hot under music + speech** (0.59–1.0 in phases
   4/6 vs ≤0.32 without music) — the proportional min-mass floor
   (`min_cluster_evidence_frac`) is what kept that debris from counting.
   Worth watching at higher music volumes.
5. **Mood contamination went unquantified tonight** — phases 4/6 read
   `excited` over genuinely excited conversation, so the song's emotion
   and the room's were confounded. The 2026-07-06 observation
   (deliberately mellow human read excited under hip-hop) remains the
   datapoint; a deliberately-flat-affect phase over vocal music is the
   missing measurement.
6. Solo speech (2a) blipped solo→pair (crowd_weight ~0.16), consistent
   with known solo behavior; mood tracked excited with one tense blip.

**M4 part (d): complete.** Measure-first baseline recorded; with (a)–(c)
green on 2026-07-06, the M4 gate is fully passed. Baseline numbers for
the M5 music-detection decision: at quiet-apartment volumes the VAD-side
gate already rejects vocals outright; M5's case must rest on louder
playback, valence contamination during speech, or harder rooms.

## 2026-07-10 — M4 gate part (d) phase 1: baseline quiet (apartment, evening)

**Setup.** Solo occupant (phases 2–6 with known participants run later
tonight), closed quiet apartment room, AC/fans off, mic input volume 34%,
dashboard fresh-started 19:25:23 with `RTR_PLAYBACK_ENABLED=0` for this
run — deliberate, so a bootstrap recommendation could not start music
during the no-playback phase (startup line confirmed shadow mode). Phase
window **19:27:23–19:32:23**; four frames banked via Good-call taps.

Protocol deviation, noted: phase 1 ran standalone ahead of phases 2–6
(separate engine run). The noise floor is an in-memory 60 s EMA
(`engine.py`, `Ema(noise_floor_tau_s)`) fed by quiescent windows, so it
does not persist across restarts — tonight's session will prepend ~2 min
of quiet before phase 2 to re-seed. Phase 1's own observations (hold /
staleness / no phantom growth) are restart-independent.

| time | bucket | stale (s) | raw_clusters | crowd_weight | speech_ratio | dBFS | playback_active | matched_cell |
|---|---|---|---|---|---|---|---|---|
| 19:28:56 | pair | 105.5 | 4 | 0 | 0 | −45.7 | false | guard/no-speech |
| 19:30:35 | pair | 205.5 | 4 | 0 | 0 | −44.3 | false | guard/no-speech |
| 19:31:36 | pair | 265.5 | 4 | 0 | 0 | −47.7 | false | guard/no-speech |
| 19:32:11 | pair | 299.5 | 4 | 0 | 0 | −54.4 | false | guard/no-speech |

**Result: expected phase 1 behavior on every axis.**

- **Bucket holds, staleness honest.** No headcount submissions in
  silence; staleness grew linearly 105→299 s while the bucket held.
  The last-window diagnostics (`raw_clusters` 4, `dispersion` 0.579,
  `fragmentation` 0.429, `smoothed_log2` 1.672) were frozen across all
  four frames — residue of the final pre-phase submission (~19:27:11,
  incidental pre-"go" audio), not live estimates. The held `pair` on a
  solo-occupant silent room is the designed "silence is absence of
  evidence" semantics, not an error.
- **VAD certified zero speech** (`speech_ratio` 0 on every frame) and the
  recommender stayed on the no-speech guard throughout — no
  recommendation fired in 5 min of silence.
- **Quiescent floor is low**: −44…−54 dBFS, far below the pool session's
  fan-inflated −10…−20 and below the prior quiet-room −28 reference.
  With `raw_ratio < 0.1` the entire phase, the 60 s-tau floor EMA was
  fully seeded well before phase end.
- **Debuggability gap (small, same family as the fixed `smoothed_log2`
  one):** the seeded `noise_floor_dbfs` isn't exposed in state or
  annotation frames, so "noise floor seeds" is inferred from quiescent
  loudness rather than read directly. Worth exposing before/during M5,
  since part (d)'s phases 3–6 lean on floor-relative terms.

## 2026-07-06 — M4 gate part (c): first real playback (apartment, evening)

Two live sessions on the Mac, ~30 min (21:07–21:37) + ~17 min re-check
(21:40–21:57), solo speaker, Spotify playing through the MacBook speakers.
All override types round-tripped, degrade/recover on quitting Spotify
worked (engine never gapped), and `tuning_report.py` read all 13 override
records back. Two real bugs found, fixed between the sessions
(commit `8438264`):

1. **Stale-queue pile-up.** The controller pushed every selection to
   Spotify's queue assuming replacement, but the queue is **append-only**
   (no replace/remove). With recommendations firing at the 30 s dwell
   floor, 12 selections queued in 8 minutes; boundaries played the OLDEST
   while the "next" label showed the newest (observed live: bar promised
   Classical, boundary delivered the jazz queued 13 minutes earlier). The
   FakeProvider in the test suite modeled the wished-for replace
   semantics, so 185 green tests had validated fiction — the fake now
   appends, and the controller holds selections locally (latest-wins) and
   pushes exactly one track inside the final `RTR_PLAYBACK_QUEUE_LEAD_S`
   (15 s) of the playing track. Re-check confirmed: 5–6 selections
   superseded each other per track, one push per boundary, label and
   boundary agreed.
2. **False played_through on provider death.** Quitting Spotify mid-track
   (the degrade test) logged a played_through weak positive for a track
   last seen at 90 s of 246 — "vanished" counted as "ended". Completion
   now requires the last observation inside the boundary window of the
   track's own end. Re-check: all four played_through lines show real
   completions (67/68, 298/302, 255/259, 219/219 s).

Sensing observations under real playback (expected, now seen live):

- **Vocal-music mood contamination is real and visible.** Hip-hop/pop
  playback pushed valence/arousal into the excited quadrant even while
  the human was deliberately mellow. This is the known v1 gap — the
  certification gate can reject non-speech, but sung vocals that pass VAD
  carry the song's emotion, not the room's. Part (d) phases 5/6 will
  quantify it; feeds the M5 music-detection decision.
- **Headcount blipped to 4** once, coinciding with the air conditioner
  starting plus laptop/body movement — consistent with the pool session's
  finding that broadband noise onset perturbs the estimator. One blip in
  ~50 min with music playing is much better than the pool baseline;
  worth a deliberate AC-on phase in a future controlled session.

Session hygiene notes: hard-refresh the dashboard after every milestone
(the browser cached the M3 page and hid the M4 UI — consider a no-cache
header); clear the Spotify queue before a session that follows a
pre-fix run.

## 2026-07-06 — UofA pool (large reverberant space, loud ventilation fan)

**Setup.** ~7 people around the laptop talking intermittently at varying
distances. Two dominant environmental factors, both new relative to all
prior (apartment) testing:

- a loud ventilation fan close enough that the mic picked it up strongly;
- a very large, hard-surfaced space — open-space acoustics, much closer to
  the large-club / dancefloor regime we eventually want to target than to
  a living room.

Audio recordings of the mic input exist outside the repo:
`UofA Pool RTR Test M3 copy.m4a` (3:22) and
`Me and Claire super excited RTR Test M3.m4a` (0:40).

### Test 1 — group of 7, intermittent chatter (`UofA Pool RTR Test M3 copy.m4a`)

- **Mood: good.** Valence/arousal sat in the *excited* quadrant, which
  matched the room.
- **Headcount: poor.** Bucket ranged `solo`..`4` against an actual ~7.
- **Speech pickup: poor at distance.** The dashboard voice-input bar
  stayed low unless the speaker was within ~3 ft of the laptop. In the
  apartment the same laptop hears speech well from ~15 ft, so the fan
  (masking/raised noise floor) and the room's reverberation are the prime
  suspects, not the mic. Undercounting follows directly: speakers the VAD
  can't hear contribute no embeddings to cluster.

### Test 2 — solo → Claire joins (`Me and Claire super excited RTR Test M3.m4a`)

Solo speech to RTR, then Claire sat down next to the laptop and we had an
animated back-and-forth about the tool.

- **Headcount tracked the transition correctly**: `solo` → `pair`. Both of
  us were within a few feet of the mic, which likely overcame the fan.
- **Mood read strongly excited — accurate** (mutual enthusiasm, genuinely
  a high point).
- **Anomaly:** at the very end the bucket jumped `pair` → `16` with no
  change in the room. See analysis below.

### What the annotation log shows (`data/annotations/2026-07-06.jsonl`)

| time | bucket | raw_clusters | crowd_weight | speech_ratio | dBFS | mood |
|---|---|---|---|---|---|---|
| 11:44:10 | solo | 1 | 0.099 | 0.60 | −9.9 | excited |
| 11:51:32 | 4 | 5 | 0.134 | 0.79 | −13.8 | excited |
| 11:52:18 | 4 | 2 | 0 | 0.04 | −20.2 | excited |
| 11:55:01 | pair | 1 | 0 | 0.21 | −18.9 | excited |
| 11:59:16 | pair | 1 | 0.215 | 0.85 | −12.6 | excited |
| 11:59:27 | pair | 1 | 0.074 | 0.85 | −9.7 | excited |
| 11:59:57 | **16** | 1 | 0 | 0.77 | −12.7 | excited |
| 13:53:45 | solo | 3 | 0.026 | 0.51 | −28.2 | flat |

Note the loudness floor: the pool session sits around −10..−20 dBFS even
during sparse speech (the fan), where the later quiet-room entry reads
−28 dBFS.

### Analysis of the `pair` → `16` jump

The `16` snapshot looks self-contradictory — `raw_clusters: 1`,
`crowd_weight: 0` — but it isn't a logging error. The published bucket is
`BucketSmoother` output (EMA in log2 space, `tau_s=20`, plus 3-update
hysteresis), while `raw_clusters`/`crowd_weight` in RoomState reflect only
the **latest** window. For the smoothed value to round to 16 and survive
hysteresis, several consecutive windows in the ~30 s before 11:59:57 must
have produced high-log2 estimates via the crowd/babble path
(`headcount.py`, `crowd_weight` blend), then subsided by the time the
snapshot was taken.

The babble path fires on exactly this session's signature: `saturation`
needs speech_ratio ≳ 0.6 (we were at 0.77–0.85) AND loudness ≳ −45..−20
dBFS (fan-inflated −9..−13), times `smear` — high within-cluster embedding
dispersion, which reverberant open-space acoustics plausibly produce even
for two speakers. When all three line up, `log2_babble` (8–1024 range)
leaks into the estimate and the EMA climbs. So the jump is most likely a
**babble-regime false positive driven by fan loudness + reverb smear**,
not a clustering bug. Two people talking excitedly near the mic in a loud
reverberant room matched the "packed room" signature.

### Takeaways / open questions

1. **Strong broadband background noise is a real hurdle** — it masks
   distant speech (kills VAD reach, starves the headcount of evidence)
   and inflates the loudness term of the babble heuristic (occasional
   massive overcounts). Both failure directions in one session.
2. **Open-space acoustics matter** and are on the roadmap (club/dancefloor
   analysis), so this isn't an out-of-scope environment — it's an early
   look at the target regime. Reverb likely smears ECAPA embeddings,
   raising `dispersion`; worth measuring directly on the pool recordings.
3. **Debuggability gap:** RoomState carries only the latest window's
   `raw_clusters`/`crowd_weight`, so a smoothed-bucket anomaly can't be
   attributed after the fact. Exposing `BucketSmoother.smoothed_log2`
   (and perhaps the last few raw estimates) in state/annotations would
   have made the `16` jump diagnosable from the log alone.
4. **Possible mitigations to explore** (not yet decided): noise-floor
   estimation so the `saturation`/babble loudness ramp keys on
   speech-band SNR rather than absolute dBFS; checking whether Silero VAD
   confidence degrades gracefully under fan noise or misclassifies it as
   speech.
5. **Next test should be the control:** a closed, quiet room with a known
   group size, to separate "M3 headcount limits" from "pool-specific
   noise/reverb effects".
