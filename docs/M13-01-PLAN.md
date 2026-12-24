# M13-01 — say when the headcount is a fallback — plan (REQUIRES-REVIEW)

**Status:** plan and D1–D4 approved by the founder as recommended, 2026-12-24.
Built, and the diff approved, the same day. This changes the
published contract (`RoomState`), so the plan and the diff both need sign-off.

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
   unclear". On the dashboard it replaces the "±n rungs" note, which would
   claim a precision the reading doesn't have.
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

## Results (2026-12-24, offline, JPad)

- Suite: 472 passed. The new and updated tests failed on the old code first.
- 07-15 gate WAV, rescue off: solo 126 / pair 110 / `3` 45, as recorded.
- `layer_review_survey.py mapper`: 30 / 24 / 18 rulebook emissions on the three
  logged sessions, unchanged. `tuning_report.py` runs on the real corpus.
- The dashboard page, driven with made-up frames in a headless browser, shows
  "count unclear" on a fallback and "±1 rung" on a counted reading.
- `bench_headcount.py --fallback`, old and new code alternated, three runs each:
  headcount p95 0.29–0.31 s old, 0.28–0.36 s new; emotion overall p95
  0.45–0.49 s old, 0.46–0.63 s new. All PASS. The top of each new range is one
  run; the other two match the old code. Both versions are slower than the M8
  README row (0.25–0.28 / 0.37–0.40 s), so that difference is the laptop today,
  not this change. The founder had more applications open than usual, which is
  the probable cause; it wasn't measured.
- Not seen live yet: that waits for the next planned session.
