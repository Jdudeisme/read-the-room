# M13-04 — drop the activity term from `energy_score` — change plan (REQUIRES-REVIEW)

**Status:** draft, 2026-12-24, awaiting the founder's decision on D1–D4.
Nothing is built. This changes the published `energy`, `trend`, `clean_energy`
and `clean_trend`, so the plan and the diff both need sign-off.

**Why.** The rule in `docs/M13-04-PLAN.md` came out as Drop (FIELD-NOTES
2026-12-24, M13-04 entry). The term reads lower on four people than on one
reader. Without it, energy separates the 11-20 group from the reader at 0.711
instead of 0.526. The evidence is one reader, one animated take and one group.

## The change

1. **`src/sensing/state.py`**: `energy_score(loudness, speech, arousal)`. The
   weights stay 0.30 / 0.25 / 0.25 and are divided by their sum, as today when
   arousal is missing. That makes them 0.375 / 0.3125 / 0.3125. No new number is
   chosen. The docstring records what was removed and why.
2. **`src/sensing/engine.py`**: both calls lose the argument.
   `activity_density` and `clean_activity_density` are still measured and
   published; only the energy score stops using them.
3. **Corpus**: annotations v4, overrides v5. No field changes, but the same
   `energy` number means something slightly different, and the version is how a
   later analysis can tell.
4. **Earlier evidence**: `m12_energy_survey.py`, `m12_session_replay.py` and
   `m13_activity_compare.py` keep the old four-term score in one shared, frozen
   helper, so their recorded numbers can still be reproduced.

## What changes for a session

Energy moves by about 0.03 at most at the median. The trend reads `stable` 3 to 7
points less often. On the three logged sessions the DJ makes the same number of
rulebook picks (30, 24, 18); 88 of 97 emissions are identical, and the rest
differ in moment or direction.

## Decisions for the founder

- **D1. Drop the term.** **Recommended**: it is the outcome of the rule.
- **D2. Leave the 0.10/min trend threshold alone.** **Recommended.** The slopes
  grow with the weights (1.25×), which is why `stable` falls. Moving the
  threshold to hide that would be a second calibration in the same step.
- **D3. Keep publishing `activity_density`.** **Recommended.** Removing a field
  would break readers of the contract. M9's live view should not lean on it,
  and its ROADMAP item will say so.
- **D4. Bump both corpus schemas.** **Recommended.**

## Verification

- Tests, failing on today's code first: the score ignores activity; its weights
  are the renormalised ones; the engine's `energy` matches it on both streams;
  `activity_density` is still on the frame.
- The recorded M12-05 volume-step shares still come out of the frozen helper.
- Replaying the three logs through the changed `energy_score` gives this plan's
  numbers.
- Full suite, `tuning_report.py` on the real corpus, and the benchmark row,
  alternated with the old code. The 07-15 headcount replay doesn't use energy,
  so it isn't affected.
- Live: covered by the next session already planned.
