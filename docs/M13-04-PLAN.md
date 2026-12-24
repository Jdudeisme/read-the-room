# M13-04 — the activity term in `energy_score` — comparison protocol (REQUIRES-REVIEW)

**Status:** D1–D4 approved by the founder as recommended, 2026-12-24. Script:
`scripts/m13_activity_compare.py`, committed before it was run on any recording;
its docstring fixes the details this protocol leaves open. **Run the same day:
outcome Drop** (FIELD-NOTES 2026-12-24, M13-04 entry). This is the measurement only: if
it supports a change, that gets its own plan and diff, because it moves
`energy`, `trend` and `clean_trend`.

**What this is.** Energy is 0.30 loudness + 0.20 activity + 0.25 speech + 0.25
arousal. Activity counts onsets against a threshold taken from the window
itself, so it reads much the same on anything. This compares it with two
replacements and with having no such term.

## What is already known (FIELD-NOTES 2026-12-24, finding 4)

Median onsets/s of the shipped term: white noise 2.00 at any level, one person
1.70–1.80, four people 1.60, hip-hop alone 2.00, jazz alone 1.60. So it already
fails condition 1 below. It carries 5–15 % of the energy variance in the logs.

## The candidates

| | what it measures |
|---|---|
| **Shipped** | today's onset count |
| **Drop** | no activity term; the other three weights are divided by 0.80, as `energy_score` already does when arousal is missing |
| **Movement** | average size, in dB, of the level change from one 64 ms frame to the next, over six octave bands (125 Hz–8 kHz) |
| **Fixed onsets** | moments per second when the level, averaged over those bands, jumps by 3 dB or more within 64 ms |

Both replacements work in dB, so playing the same sound louder doesn't change
them. The bands and the 3 dB (a doubling of power) are fixed here and will not be
tuned. To enter `energy_score`, a replacement is scaled so that white noise is 0
and C3's median is 1, clipped.

## The recordings

- **Calm:** the founder reading. 10-09 C1 and C4; 11-20 S-C1 and S-C2.
- **Lively:** 10-09 C3 (animated talk); 11-20 G-C1 and G-C2 (four people).
- **Nothing happening:** white noise at two levels, and the quiet stretches of
  the no-music takes.
- **Music alone:** the 11-20 S-MO takes, raw and after the canceller.
- **Volume steps:** 11-20 S-VS-Ib and G-VS-I, 10-26 S-VS-I.
- **Logged sessions:** 12-10, 12-18, M8 smoke. They hold no audio, so only
  Shipped and Drop can be replayed on them, from the logged fields. The control
  is that Shipped reproduces the logged `energy`.

Everything runs on the engine's schedule (5 s window, 2 s hop, its EMAs).

## The rule

"Separation" is the chance that a random lively window has higher energy than a
random calm one from the same day (0.5 is no separation). Intervals are 95 %,
from resampling 20 s blocks, because neighbouring windows overlap.

A **replacement** passes only if all four hold:

1. **Quiet reads low.** Its median on white noise and on the quiet stretches is
   below its median on every calm and lively take.
2. **Lively reads higher.** Its median on each lively take is above its median on
   both calm takes of the same day.
3. **It earns its place.** Energy with it separates lively from calm better than
   Drop does, with the interval of the difference above zero, on both days.
4. **It does no harm on a volume step.** On each step take, `clean_trend` reads
   `rising` after the step on less than 0.20 more of the ticks than with Shipped
   (0.20 is the size M12-05's Rule 2 already counts as a real difference).

Then:

- **One passes:** a change plan for it. If both pass, the one with the larger
  gain in 3, taking the smaller of its two days.
- **None passes:** a change plan for **Drop**, if Drop meets condition 4 and isn't
  shown to separate worse than Shipped (the interval of Drop − Shipped is not
  wholly below zero on either day).
- **Otherwise:** the term stays as it is.

Reported but not ruled on: music alone, the share of `rising` / `stable` /
`falling` ticks on the logged sessions, and the size of the change in `energy`.

## What it can't show

- Lively and calm are one speaker's reading against one animated take and one
  group of four. On 11-20 the lively takes also have more people in them.
- "Lively" is the run sheets' instruction, not a rating of how the room felt.
- With one lively and two calm takes on 10-09, the intervals cover variation
  inside those takes, not between occasions.
- Nothing here says what the DJ should do with a better energy number.

## Decisions for the founder

- **D1. Activity means "how much is going on, whatever the loudness".**
  **Recommended.** Loudness already has its own term.
- **D2. Only these candidates, with nothing tuned.** **Recommended.** With seven
  talk takes, trying many settings would find one that wins by luck.
- **D3. The rule above.** It leans towards dropping: a term that can't tell noise
  from talk has to be shown useful to stay. **Recommended.**
- **D4. Existing recordings only.** **Recommended.** New takes wait until
  a result needs confirming.
