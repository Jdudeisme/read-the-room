# M13-02 — is "alone or not" measurable from voice spread? — protocol (REQUIRES-REVIEW)

**Status:** D1–D5 approved by the founder as recommended, 2026-12-24. Script:
`scripts/m13_alone_or_not.py`, with stage 1's takes and stop rule, committed
before it was run on any recording. **Stage 1 run the same day: go, cut fixed at
0.8913** (FIELD-NOTES 2026-12-24, M13-02 entry). Stage 2 has not been recorded: run
sheet `docs/LIVE-SESSION-M13-02-STAGE2.md`, scoring in the same script. This is a measurement: it publishes nothing, and a pass
only earns a separate change plan.

**The question.** Can RTR tell one person from two or more by how different the
voice segments in the last 90 s are from each other, without counting anybody?
A yes would give a fallback headcount something true to say, and may explain
M12-07's phantom pairs.

## What is known, and a flaw in it (FIELD-NOTES 2026-12-24, finding 2)

- On JPad, the **median** distance between segments was 0.48–0.73 for the founder
  alone and 0.75–0.96 for one group of four.
- **The median is the wrong statistic for two people.** If one of them does a
  share *p* of the talking, only 2p(1 − p) of the segment pairs join different
  voices: 50 % at an even split, 42 % at 30/70, 32 % at 20/80. So the median pair
  is usually one person against themselves, and a pair can read as alone. Four
  even talkers give 75 %, which is why the group looked clear.
- **The upper quartile** (75th percentile) looks at the most different quarter.
  By the same arithmetic it can see a second person who does about 15 % of the
  talking or more. The price: one person's own spread is wider up there too.
  It has not been computed on any recording.

## Stage 1 — existing recordings, offline, no people needed

All JPad takes with a known number of people, on the engine's certified speech,
cut into segments that don't overlap (as `layer_review_survey.py distance`), on the upper quartile (the median is reported
beside it):

- **Alone:** the 16 no-music founder takes, and the S-MX takes of 10-26 and 11-20
  after the canceller.
- **Not alone:** 11-20 G-C1, G-C2 and the G-MX takes after the canceller.
- Music takes count only if the canceller locked. Gated takes stay out.
- **Reported only:** the 12-10 clip; and the 07-15 and 09-30 recordings, which
  came from other microphones.

Each take gets one value: the median of its buffers.

- **Stop** if any alone take reads as high as any not-alone take. The idea is
  dropped, and nobody is asked to record anything.
- **Otherwise the cut is fixed**: halfway between the highest alone take and the
  lowest not-alone take. It is written into FIELD-NOTES before stage 2 is
  recorded, and never moved afterwards.

Stage 1 can't pass the idea. It has one solo voice and no pairs.

## Stage 2 — new voices, recorded by the founder

> **Amended 2026-12-24 (founder), before any take was recorded.** A visit may have
> one guest instead of two. That is the takes below without V2: three alone, and
> two with the founder. At least one visit must have two guests, so some pair is
> two new voices, and the script gives no verdict without one. It is a test of its
> own, not part of the M12-09 re-run evening (replaces D5). The rule and the cut
> are unchanged.

At least **four people other than the founder**, two at a time, on JPad's own mic
at its usual setting. 200 s a take. For two guests:

| takes | who talks | music |
|---|---|---|
| 2 | each guest alone, talking naturally | none |
| 2 | each guest alone, animated (laughing, varying pitch) | none |
| 2 | each guest alone, talking naturally | H at 66 % |
| 3 | each pair: founder + guest 1, founder + guest 2, both guests | none |
| 3 | the same pairs | H at 66 % |

That is 12 takes, about an hour with changeovers. H is the vocal hip-hop track,
which came closest to reading as a second person. During a solo take the others
stay silent or leave the room. Pairs talk as they normally would; who talked more
is noted, not steered.

Everyone is told before recording starts that they are being recorded to build
RTR. If anyone objects, nothing is recorded. Recordings stay on the laptop, and
the notes use V1, V2 and so on, not names. The founder runs the session; Claude
writes the run sheet once stage 1 has passed, and never starts a capture.

## The rule for stage 2

A take reads right when its value is on the correct side of the cut. A take where
the canceller never locked, or with too little speech for a reading, is recorded
again; if it can't be, it is left out and said so.

1. **Without music:** every solo take reads alone, and at most one pair take is
   missed.
2. **With music:** the same.
3. **Better than today:** over the same takes, it misreads fewer than the shipped
   headcount does (`solo` or not, by the bucket shown most in the take).

Solo takes get no misses because a phantom second person is the worse error in
this project. One missed pair is the allowance for noise.

- **1, 2 and 3 hold:** a change plan for publishing it.
- **1 and 3 hold, 2 fails:** filed as working only without music, with no change
  plan. RTR normally has music on.
- **Otherwise:** dropped, and M13-02 closes.

## What it can't show

- **Four voices are few.** Even with no misses, the share of people it fails on
  could still be as high as about half (53 %, 95 % bound); with eight voices,
  31 %. A pass means worth building and watching, not proven.
- Only this laptop's mic. The planned venue mic would need its own cut.
- Not how many people there are, and not whether a silent person is there.
- Two people with very similar voices may read as one. That is the accepted
  trade in this project, but it would count as a missed pair here.

## Decisions for the founder

- **D1. Upper quartile instead of the median.** **Recommended**, for the
  arithmetic above. Choosing it now, before it is measured, keeps it honest.
- **D2. Stage 1 first, and stop there if it fails.** **Recommended.**
- **D3. At least four new voices.** **Recommended** as the least that is worth
  an hour of people's time; eight would say much more.
- **D4. The rule above**, with no misses on solo takes. **Recommended.**
- **D5. Stage 2 can share an evening with the M12-09 re-run**, before the music
  session starts. **Recommended** if the same people are there anyway.
