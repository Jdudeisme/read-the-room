# M13-01 — say when the headcount is a fallback — plan (REQUIRES-REVIEW)

**Status:** draft, 2026-12-24, awaiting the founder's decision on D1–D4.
Nothing is built. This changes the published contract (`RoomState`), so the
plan and the diff both need sign-off.

**What this is.** When no voice cluster passes the min-mass floor, the
estimator returns 1 and RTR publishes `solo`. The number is a default, and
nothing says so. This plan makes it say so, and changes nothing else.

## The evidence (FIELD-NOTES 2026-12-24, finding 1)

- 12-10, four people: 73 % of fresh `solo` frames were the fallback, at 0.66
  median confidence. 10-09, one person: 1 %, at 0.03.
- Replayed controls: four people, 0.00 and 0.59 fallback on the two takes; one
  person, 0.00 on all three.
- **So the fallback isn't the whole undercount.** G-C1 read four people as a
  counted `pair`, and this plan leaves that as it is.
- **Fallback means "couldn't count", not "more than one".** It showed up almost
  only with groups in this data, but nothing in the mechanism guarantees that.

## The change

1. **`src/sensing/headcount.py`**: `Estimate` and `HeadcountReading` carry
   `basis`: `"counted"` when at least one cluster passed (or was rescued),
   `"fallback"` when none did. The count, crowd weight and confidence are
   untouched.
2. **`src/sensing/state.py`, `engine.py`**: `RoomState.headcount_basis`, `None`
   until the first reading. It describes the newest estimate, while the bucket
   is smoothed over ~20 s, so the two can disagree for a few updates (12-18 has
   `pair` frames on a fallback estimate). The field comment says so.
3. **Dashboard and console**: a fallback reading shows the bucket with "count
   unclear".
4. **Corpus**: the field rides in the state snapshot; both record schemas go up
   by one, as M12-04 did. Older records need no rewrite: `headcount_raw_clusters`
   and `headcount_fragmentation` already identify them.

## Decisions for the founder

- **D1. An additive field, not a new bucket.** **Recommended.** A new bucket
  value would need rulebook rows and would break every reader of the ladder.
- **D2. Leave the confidence and the mapper alone in this step.**
  **Recommended.** Under the 0.35 guard, the DJ holds instead of picking: 12-10
  drops from 30 rulebook recommendations to 13. What the DJ should do when the
  count is unclear is a product decision, and M13-02 may give it something
  better than "hold". The cost of waiting: the wrong confidence keeps being
  published, next to a field that says not to trust it.
- **D3. The wording "count unclear".** **Recommended** over "more than one",
  which the evidence doesn't support.
- **D4. Bump both corpus schemas.** **Recommended** (invariant 9).

## Verification

- New tests, failing on today's code first: twelve equal voices give `fallback`;
  one voice, and one voice with stray fragments, give `counted`; the field
  reaches the frame; it is `None` before the first reading.
- The existing headcount tests stay green unchanged.
- `m7_replay_session.py` on the 07-15 WAV still gives solo 126 / pair 110 /
  `3` 45.
- `layer_review_survey.py mapper` gives the same emissions as today on the three
  logged sessions, since the mapper isn't touched.
- `tuning_report.py` runs on the new schema.
- Live: covered by the next session already planned; no session of its own.
