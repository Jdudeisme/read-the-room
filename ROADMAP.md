# ROADMAP — Read the Room, post-M7

Goals, in priority order (founder direction, 2026-09-30):
**(1) the laptop reads the room and plays the right music.** The laptop's own
microphone reads the room it is in, for parties of different sizes, and the
right music plays from the laptop's own speakers, without that music corrupting
the reading (M8, then M12). **(2) Commercialization readiness:** a codebase a
small team can onboard onto and ship (M10). **(3) Later: live-demo readiness**,
a 60+ minute live event where a musician performs while RTR visibly responds,
ending with export of a shareable "energy curve" artifact of the session (M9).
External microphones and venue speakers follow when the founder opens M11.

Ground rules for the executing agent:

- **M7 is merged (2026-09-30) and work proceeds.** Its gate closed with part (f)
  on 2026-09-30 (docs/FIELD-NOTES.md, README M7 gate). Every item below
  branches from `main`. Do not push anything to the M7 branch; it is historical.
- **Milestones are evidence-gated** (repo convention): a milestone closes only when
  its stated gate is observed and recorded (docs/FIELD-NOTES.md entry + README gate
  table row), never when its items are merely merged.
- **Sequencing is load-bearing:** M8 makes the engine safe to change; nothing that
  modifies `src/sensing/engine.py` may land before M8-01/M8-02 are complete.
- **M12 comes before M9** (founder direction, 2026-09-30). Handle RTR's own
  playback from the laptop first; live-musician work (M9) follows. M12 is placed
  between M8 and M9 below so the reading order is the priority order.
- Items tagged **REQUIRES-REVIEW** must not be executed autonomously: get explicit
  human sign-off on the plan *and* the diff. They touch the audio path, published
  sensor semantics, or session/corpus capture.
- Findings referenced as "AUDIT finding N" are from `AUDIT.md` (2026-07-19).

---

## M8 — Trust the engine offline

> **Gate passed 2026-10-09** on JPad (FIELD-NOTES 2026-10-09; README M8
> gate). M8-01/02/03/04/06/07/08/09/10 done; M8-05 shelved (ledger,
> Finding 3).

**Charter.** M7 proved the headcount middle; M8 proves the *engine orchestration*
— the code that composes VAD, emotion, the M6 music-aware correction, and
headcount every tick — without a live session. Today `Engine._tick`,
`_bank_evidence`, and `_correct` (engine.py:185–390) have zero direct tests, so a
regression in the M6 estimator wiring can only be caught at a live gate; every
correctness fix in this milestone is blocked behind making that code testable.
**Gate:** (a) `pytest` green with a new `tests/test_engine.py` (or equivalent)
suite covering the enumerated scenarios below, all runnable offline in seconds
with no models; (b) `bench_headcount.py --fallback` re-run on the reference
machine (JPad) lands within run-to-run variance of the last reference-machine
README row, not the historical Mac rows (README convention — refactors add no
compute); (c) a 10-minute live dashboard smoke on JPad shows corrections, banking, and
headcount behaving as before (statuses ready, "hearing through music" chip fires
during a playback test, no exceptions in the log).

### M8-01 — Extract the music-aware correction into an engine-thread collaborator

- **Problem:** The M6 pull-estimator wiring is inlined in `Engine._tick` /
  `_bank_evidence` / `_correct` (src/sensing/engine.py:185–390). It touches only
  `_signatures`, `_clean_baseline`, and `_last_banked_at`, but cannot be unit
  tested because it is welded to the tick loop, the workers, and the audio source
  (AUDIT finding 1).
- **Why it matters:** This is the single highest-leverage change for both goals.
  Demo: the next estimator regression gets caught by pytest instead of on stage.
  Commercialization: the engine is the file a new team member fears most; a
  seam here is the difference between "readable" and "don't touch".
- **Scope:** `src/sensing/engine.py`, new module `src/sensing/music_aware.py` (or
  extend `src/sensing/music.py`). The collaborator owns: freshness check, dedup by
  `reading.at`, clean/mixed classification, baseline updates, pull-sample banking,
  basis selection (pull vs standalone vs none), correction application, and the
  discount-floor confidence fallback. The engine keeps: worker submission,
  reference-tap plumbing (`submit_reference`/`pop_reference`), EMA smoothing, and
  publishing. **Out of scope:** any behavior change whatsoever; `music.py`
  primitives (`dominance`, `apply_correction`, `TrackSignatureStore`,
  `CleanBaseline`); the workers; headcount; config values.
- **Acceptance criteria:**
  - A pure refactor: for any sequence of (reading, playback_active, track_id,
    dominance, now) inputs, the new collaborator produces byte-identical published
    `valence`/`arousal`/`emotion_confidence`/`emotion_correction` values to the
    pre-refactor code. Demonstrate with a characterization test written **before**
    the refactor: drive the old inline logic and the new collaborator with the
    same scripted 50+ step sequence (covering clean → mixed → track-change →
    playback-stop) and assert identical outputs.
  - All 288 existing tests pass unmodified.
  - The engine no longer references `_last_banked_at`, `_clean_baseline`, or
    signature basis selection directly.
- **Risk notes:** A naive extraction changes semantics silently. The traps:
  (1) `_last_banked_at` dedup keys on `reading.at`, not tick time — preserve
  exactly; (2) the freshness bound is `emotion_min_interval_s + hop_s`, computed
  from config at call time — do not bake it into the collaborator's constructor;
  (3) `CleanBaseline.update` must happen **only** for fresh, deduped, clean
  readings, and `add_pull_reference` only when dominance ≥ `music_pull_m_floor`
  AND the baseline is younger than `music_baseline_max_age_s` — keep the early
  `return` structure; (4) the discount floor multiplies confidence only when
  `_correct` returns None *and* dominance > 0; (5) `TrackSignatureStore` is
  engine-thread-only by contract (music.py docstring) — the collaborator must be
  called from the tick only, never from a worker.
- **Effort:** M

### M8-02 — Engine orchestration test suite

- **Problem:** No `tests/test_engine.py` exists; the composition logic (AUDIT
  finding 1) and the engine→bridge→mapper live path (AUDIT test-suite note) are
  exercised only via live sessions or `FakeEngine` stubs.
- **Why it matters:** Demo: gate-critical wiring becomes regression-checked
  offline. Commercialization: the suite is executable documentation of the tick
  contract.
- **Scope:** New `tests/test_engine.py` (+ fixtures in `tests/conftest.py` if
  needed). Build a fake audio source (satisfying the `AudioSource` protocol,
  engine.py:51) and fake emotion/headcount workers or a scripted collaborator.
  **Out of scope:** changes to `src/` beyond what M8-01 already landed; loading
  real models in tests (suite must stay offline and fast).
- **Acceptance criteria — each of these is a distinct test that fails if the
  behavior regresses:**
  - Dedup: the same `EmotionReading` (same `.at`) surfaced across 3 ticks banks
    exactly one baseline update / pull sample.
  - Freshness: a reading older than `emotion_min_interval_s + hop_s` banks
    nothing.
  - Clean vs mixed: playback off → baseline updates; playback on with dominance
    ≥ `music_pull_m_floor` and a fresh baseline → exactly one pull sample of
    value `(reading − baseline) / m`; dominance between `music_baseline_m_max`
    and `music_pull_m_floor` → neither.
  - Stale baseline: with the baseline older than `music_baseline_max_age_s`, a
    mixed reading banks no pull sample.
  - Basis order: pull signature (≥ min_refs) beats standalone beats discount
    floor; the published `emotion_correction` dict carries the right `basis` and
    `refs`.
  - Discount floor: with no usable signature and dominance m, published
    confidence equals `raw_conf * (1 − γ·m)` clamped at 0.
  - Track boundary: a fresh reading corrected under track A, then track B
    becomes current — assert the *current* (possibly wrong-track) behavior as a
    pinned characterization test with a comment referencing M8-03, so the fix
    changes a test deliberately rather than silently.
  - Playback stop: playback_active flips false while a reading is fresh — pin
    current behavior (uncorrected EMA feed) the same way.
  - Consumer isolation: a consumer whose `on_state` raises does not prevent the
    next consumer from receiving the state (engine.py:162–166).
  - Publish path: `noise_floor_dbfs` only updates on raw_ratio < 0.1 windows;
    mood is None once staleness exceeds `emotion_max_staleness_s`.
- **Risk notes:** Do not mock `time.monotonic` globally (workers use it on other
  threads); inject timestamps through the tick path instead — the engine already
  threads `now` explicitly through `_bank_evidence`/`latest`. Keep the fake
  source's ring buffer real (use `RingBuffer`) so `read_since` position
  arithmetic is exercised.
- **Effort:** M

### M8-03 — Fix stale-reading correction: bind corrections to the reading's context — REQUIRES-REVIEW

- **Problem:** AUDIT finding 2. The engine re-feeds the latest (possibly stale)
  reading into the V/A EMAs every tick, but corrects it with the *current* tick's
  track and dominance (engine.py:255–279). Across a track boundary a reading from
  track A is corrected with track B's signature for up to
  `emotion_min_interval_s + hop_s`; when playback stops, a still-fresh
  contaminated reading feeds the EMA fully uncorrected until it ages out.
- **Why it matters:** Corpus integrity: published valence/arousal is what gets
  stamped into annotations and overrides; a few seconds of wrong-track
  correction per boundary is exactly the drift the M6 estimator exists to remove.
- **Scope:** The M8-01 collaborator (and `src/sensing/engine.py` only where the
  collaborator's inputs are assembled): capture `(playback_track_id, dominance)`
  *at the tick where a reading first appears* and reuse that pair for the
  reading's remaining lifetime. Update the two pinned characterization tests
  from M8-02. **Out of scope:** the EMA re-feed design itself (feeding the latest
  reading every tick is intentional smoothing); signature storage; worker code.
- **Acceptance criteria:**
  - The M8-02 track-boundary test now asserts the correction uses track A's
    signature for A's reading even after B starts.
  - The playback-stop test now asserts a reading taken during playback remains
    corrected (with its captured context) after playback stops, and a reading
    taken after the stop is uncorrected.
  - `emotion_correction.track_id` published on a frame always names the track
    the correction was computed against.
  - Live smoke (part of the M8 gate): during a playback session with a track
    change, the log/frames never show `emotion_correction.track_id` ≠ the track
    that was playing when the reading landed.
- **Risk notes:** The captured context must be per-*reading* (keyed by
  `reading.at`), not a second engine-level "last track" variable — otherwise
  rapid submit/complete interleavings re-introduce the bug. Do not capture
  context at *submit* time inside the worker (the worker must stay ignorant of
  playback; the reference-tap path already handles the music-only case).
  REQUIRES-REVIEW because it changes published sensor values that feed the
  corpus.
- **Effort:** M

### M8-04 — Resampler tests + fractional-position edge

- **Problem:** AUDIT finding 8c. `Resampler` (src/sensing/audio.py:80–115) is the
  only untested class in `sensing`; `_frac` can go slightly negative across
  blocks (audio.py:114), silently clamped by `np.interp`.
- **Why it matters:** Demo: any mic that opens at 48 kHz resamples live on
  stage, so this code must not be a black box. The retired Mac's mic path could
  open at 48 kHz (the 2026-07-15 gate ran on that hardware). JPad's built-in
  array opens natively at 16 kHz and skips the resampler, but the XVF3800 on
  WASAPI opens at 48 kHz (FIELD-NOTES 2026-09-23), and M11's venue mics may
  too. Treat the resampler as demo-critical.
- **Scope:** New tests in `tests/test_state.py` or a new `tests/test_audio.py`;
  a minimal fix in `audio.py` for the fractional edge **only if** the tests
  demonstrate output-rate drift. **Out of scope:** replacing the resampler with
  scipy (the no-scipy constraint is documented in the class docstring); MicSource
  / PortAudio code.
- **Acceptance criteria:**
  - Block-boundary invariance: resampling a 10 s 48 kHz sine in one call vs. in
    93-sample odd-sized blocks yields sample counts within ±2 and max absolute
    sample difference below a stated tolerance in the steady-state region.
  - Rate correctness: total output samples over 10 s of 48 kHz and 44.1 kHz
    input are each within 0.1% of `duration * 16000`.
  - A test asserts `_frac` stays ≥ 0 across 1000 random-sized blocks, or the
    edge is fixed and the test asserts the fix.
- **Risk notes:** Do not "fix" the negative `_frac` by clamping to 0 (that is
  what already effectively happens and it drops phase); the correct invariant is
  frac ∈ [0, ratio). Tolerances must account for the FIR group delay
  ((TAPS−1)/2 samples) — compare steady-state, not the first 63 samples.
- **Effort:** S

### M8-05 — `separation_score`: all-singleton case returns None, not 0.0 — REQUIRES-REVIEW — **SHELVED 2026-10-09**

> **Shelved (founder, 2026-10-09)** before any code changed: the premise
> below ("masked because count_pressure and smear are ~0") is false, and
> the change as specced turns loud fragmented crowds into a solo reading.
> Evidence and disposition: the ledger entry "Finding 3" at the end of
> this file. The charter is kept as written, for the record.

- **Problem:** AUDIT finding 3. When every cluster is a singleton (n ≥ 3),
  `separation_score` returns 0.0 (src/sensing/headcount.py:275), which
  `sep_collapse` reads as maximal collapse (headcount.py:549) — the same
  "undefined read as collapsed" class the M7 sep_collapse fix corrected for the
  single-cluster case. Currently masked because count_pressure and smear are ~0
  in that scenario.
- **Why it matters:** Corpus integrity / demo: a latent inversion in the crowd
  blend is exactly what M7 spent a milestone rooting out; the next calibration
  pass could unmask it.
- **Scope:** `src/sensing/headcount.py` (`separation_score` return; verify
  `sep_collapse` and the confidence term `(separation or 0.0)`,
  headcount.py:570, still behave sensibly with the new None). Tests in
  `tests/test_headcount.py`. **Out of scope:** any ramp/threshold value; the
  rescue path; BucketSmoother.
- **Acceptance criteria:**
  - New test: 3 mutually distant singleton embeddings → `separation_score`
    returns None; the resulting `Estimate.crowd_weight` equals what the
    dispersion evidence alone implies (mirroring the M7 single-cluster
    semantics), asserted against a hand-computed value.
  - Existing 40 headcount tests pass unmodified (if any fail, the change is not
    the minimal one — stop and re-read).
  - Offline replay evidence, repo convention: re-run
    `scripts/m7_replay_session.py` on the 2026-07-15 gate WAV before and after;
    the per-bucket hop histogram must be identical (this scenario should not
    occur in that recording — identical output is the no-regression proof).
- **Risk notes:** `count_conf = evidence * max(0.2, min(1.0, 0.4 + (separation
  or 0.0)))` already treats None as neutral — do not "improve" it in passing.
  This must land **after the M7 merge** (it touches the file the M7 gate is
  validating). REQUIRES-REVIEW: published headcount semantics.
- **Effort:** S

### M8-06 — Serialize Spotify token refresh

- **Problem:** AUDIT finding 4. `_access_token`/`_refresh`
  (src/playback/spotify.py:127–161) run unlocked from both the controller worker
  and the HTTP threadpool; Spotify rotates refresh tokens on PKCE apps, so a
  concurrent double-refresh can persist the losing token and force manual
  re-auth ("degraded" mid-event).
- **Why it matters:** Demo: a mid-set forced re-auth is a show-stopper.
- **Scope:** `src/playback/spotify.py` only: a `threading.Lock` around the
  check-expiry-then-refresh critical section. Test in `tests/test_spotify.py`.
  **Out of scope:** controller code; auth flow (`spotify_auth.py`); retry policy.
- **Acceptance criteria:**
  - New test: two threads call a token-requiring method simultaneously through
    `httpx.MockTransport` with an expired cache; the transport records exactly
    one POST to the token URL.
  - The lock covers only token state (read cache, decide, refresh, write
    cache); a test or assertion demonstrates API request I/O
    (`_client.request` to API_BASE) is never made while the lock is held.
- **Risk notes:** Match the repo's outside-the-lock discipline
  (controller.py:239–355): the token POST itself is I/O and *must* happen under
  the lock here (that's the point — one refresher), but the subsequent API call
  must not. Double-checked locking: re-read expiry after acquiring, so the
  second thread returns the fresh token instead of refreshing again. Don't
  forget the 401-retry path (spotify.py:176) reaches `_refresh` too.
- **Effort:** S

### M8-07 — Idempotent shutdown

- **Problem:** AUDIT finding 5. `engine.run()`'s finally and the dashboard main
  thread (src/dashboard/__main__.py:167) both call `Engine.stop()`;
  `MicSource.stop()` (src/sensing/audio.py:159–163) is an unlocked
  check-then-act, and `TrackSignatureStore.flush()` can run concurrently with
  the engine thread's own flush.
- **Why it matters:** Demo: shutdown races surface as scary tracebacks in front
  of an audience and can corrupt the signatures file's final write.
  Commercialization: embarrassing in any packaged form.
- **Scope:** `src/sensing/engine.py` (`stop()` guarded by a once-flag/lock),
  `src/sensing/audio.py` (`MicSource.stop`, `SynthSource.stop` idempotent under
  a lock). **Out of scope:** worker `stop()` methods (already event-based and
  idempotent); uvicorn lifecycle; signal handling.
- **Acceptance criteria:**
  - New test: `Engine.stop()` called from two threads concurrently 100× with a
    fake source — source `stop()` observed exactly once per run, no exceptions.
  - New test: `MicSource`-shaped double-stop (with `_stream` a Mock) calls
    `stream.stop()`/`close()` at most once.
  - Existing suite green.
- **Risk notes:** Don't make `stop()` block on `join()`ing daemon workers — the
  current non-joining design is deliberate (daemon threads, latest-wins). The
  flush must still run exactly once even if the *first* stop was the engine
  thread's own finally.
- **Effort:** S

### M8-08 — `pause()` 403 handling: swallow only "already paused"

- **Problem:** AUDIT finding 8d. `pause()` treats any 403 as "goal state holds"
  (src/playback/spotify.py:241); 403 also covers Premium-required and device
  restrictions, where it does not.
- **Why it matters:** Demo: a skip-to-silence that silently fails leaves music
  playing against the operator's intent, with "logged ✓" on screen.
- **Scope:** `src/playback/spotify.py` `pause()` only: parse the error body's
  `reason` field and swallow only the already-paused/no-op class; re-raise the
  rest. Tests in `tests/test_spotify.py` via MockTransport. **Out of scope:**
  other endpoints' error handling; controller retry logic.
- **Acceptance criteria:**
  - Test: 403 with a restriction/premium `reason` in the body → `ProviderError`
    raised with `.status == 403`.
  - Test: 403 with an already-paused-class body (and a body-less 403, the
    ambiguous case — document the chosen default in a comment) behaves as
    specified.
- **Risk notes:** Spotify's error body shape is
  `{"error": {"status", "message", "reason"?}}` and `reason` is not always
  present — the ambiguous no-reason case should stay permissive (current
  behavior) so a mid-demo pause against an already-paused player doesn't start
  raising. Cite the observed body shapes in the test fixtures.
- **Effort:** S

### M8-09 — `/annotations` handler: move file I/O off the event loop

- **Problem:** AUDIT finding 8e. The annotations endpoint is `async def` but
  appends to disk synchronously (src/dashboard/app.py:82–93); the overrides
  endpoint is already correctly sync (app.py:96).
- **Why it matters:** Commercialization polish; at demo write rates it's
  harmless, but it's a one-word fix and removes a class of "why did the
  websocket hiccup" mysteries.
- **Scope:** `src/dashboard/app.py`: change `async def annotate` to `def`
  (FastAPI threadpool), mirroring the overrides handler and its docstring.
  **Out of scope:** everything else in the file.
- **Acceptance criteria:** `tests/test_dashboard.py` suite passes unmodified;
  the handler is `def`, with the same one-line rationale comment style as the
  overrides handler.
- **Risk notes:** `note_tap()` and `append_annotation` are thread-safe already
  (PresenceGate docstring documents the tolerated float race) — do not add
  locking.
- **Effort:** S

### M8-10 — Resolve the `httpx2` dev dependency

- **Problem:** AUDIT packaging note. `pyproject.toml:53` lists `httpx2` in the
  dev extras — an unusual package name; Starlette's TestClient normally needs
  only `httpx`. If it's a typo'd or abandoned third-party package it is a supply
  chain risk installed on every dev machine.
- **Why it matters:** Commercialization: dev-environment supply chain hygiene.
- **Scope:** `pyproject.toml` dev extras; verification only otherwise.
  **Out of scope:** runtime dependencies; version pins (the torch/numpy pins are
  load-bearing and documented — do not touch).
- **Acceptance criteria:** Either (a) `httpx2` removed and the full suite passes
  in a **fresh** venv built from `pip install -e .[dev]`, or (b) a comment in
  `pyproject.toml` documenting exactly which import breaks without it,
  reproduced in the fresh venv. The fresh-venv run is the evidence either way.
- **Risk notes:** Test in a clean venv, not the current one — the current env
  may satisfy the import from an unrelated install. Note the existing comment
  claims newer Starlette "requires the httpx2 package specifically"; verify
  against the *pinned* dependency resolution, not the claim.
- **Effort:** S

---

## M12 — Hear the room, not the playlist: RTR's own playback out of the analysis

**Charter.** RTR plays music into the room it is measuring, and today that music
reaches headcount, emotion and energy as if it were the room. The 2026-09-30
part (f) session measured it on JPad's built-in array at 32 % Windows volume
(FIELD-NOTES 2026-09-30, night):
- vocal hip-hop **passed** the 0.75 playback certification threshold: only 8.6 %
  of its VAD chunks fell in the band the threshold removes, against 34 % for an
  instrumental track;
- the certified rap entered the speaker-embedding buffer as a voice and read
  three people as `solo` (117 of 143 hops); the same three people read
  `pair`/`3` within 30 s of the music changing to jazz.

09-24 found the louder regime ("at listening volume the music is the crowd"),
and M11's charter lists "sung vocals passed certification and clustered as
voices" for the XVF3800. M5-PROPOSAL Deliverable 3 deferred the music-detection
gate because the threshold "already rejects sung vocals outright" (Mac, Pop).
On this hardware and content it does not. That is M5's own build trigger (ii),
"phantom certification the threshold gate can't hold". Energy is exposed
through the same path: `energy_score` takes loudness, onset activity and
certified `speech_ratio` from room-plus-music audio with no correction, and the
M6 correction covers valence and arousal only.

M12 removes **RTR's own playback**, which it knows exactly, from every layer:
- cancel it against a captured reference before analysis;
- refuse to certify what cancellation leaves behind;
- compute energy on what remains.

**Out of scope:** live music that is not RTR's playback (M9: there the music
*is* the room's energy), and venue speakers or external arrays (M11, whose
M11-04 is the hardware analogue of M12-02).

**Sequencing.** M12 comes after M8-01/M8-02 (M12-03 and M12-04 change the
engine's certification point and energy) and before M9 (founder direction,
2026-09-30). Every item touches the audio path or published sensor semantics,
so each is REQUIRES-REVIEW.

**Gate:**
- (a) **Offline:** the 2026-09-30 recording replayed through the M12-03 gate,
  with the per-segment table compared against the "before" table in
  FIELD-NOTES 2026-09-30 (night), from `data/partf-replay/` or a regenerated
  equivalent. The recording has no reference channel, so this exercises only
  the reference-free part of M12-03.
- (b) **Live:** the M12-05 protocol run once on JPad by a human, with ≥ 3
  people, the pre-registered decision rule applied, and the result recorded in
  FIELD-NOTES and the README gate table.
- (c) **Budget:** a `bench_headcount.py --fallback` row on the reference
  machine with the M12 path enabled, inside the ~1.66 s headcount budget, with
  the DSP heartbeat still never blocking.

No target numbers: the gate is the protocols run and the decisions recorded
with their measurements.

### M12-01 — Playback reference capture (loopback) — REQUIRES-REVIEW

- **Problem:** Nothing in RTR hears what the laptop is sending to its
  speakers. Without that reference, music can only be *guessed* out of the mic
  signal.
- **Why it matters:** RTR's playback is the one interference source known
  sample-for-sample. A reference turns removing it from a classification
  problem into a cancellation problem, and every later item builds on it.
- **Scope:** A second capture stream of the default output device's mix
  (Windows WASAPI loopback), time-aligned to the mic ring:
  - a read-only probe script first: measure the mic-vs-reference delay and its
    drift over 30 minutes on JPad, with Spotify at the 09-30 settings (32 %
    Windows, 100 % Spotify) and at 75 %;
  - then a `ReferenceSource` beside `MicSource`, off by default
    (`RTR_PLAYBACK_REFERENCE_ENABLED=0`, house pattern: config field with
    provenance, `from_env`, `.env.example`).

  The reference is **never written to disk** by default: it is the music plus
  any other system sound (notifications, calls), so persisting it is a new
  capture of room-adjacent data.

  **Out of scope:** macOS (loopback needs a virtual device there, and the Mac
  was retired on 2026-09-30, so there is no macOS target), and any new dependency without its own evidence event,
  given `pyproject.toml`'s load-bearing pins. Whether the current audio stack
  can open a WASAPI loopback is the probe's first question.
- **Acceptance criteria:** FIELD-NOTES records the measured delay, its drift,
  and the reference level at both volumes. The probe shows the reference
  tracks Spotify's play, pause and skip within one hop.
- **Risk notes:** System sounds share the loopback, so the reference is
  "everything the laptop plays", not only Spotify. Clock drift between
  devices can defeat a fixed delay; measure before choosing an alignment
  method.
- **Effort:** M

### M12-02 — Reference-based playback cancellation on the built-in array — REQUIRES-REVIEW

- **Problem:** With a reference (M12-01), the playback component of the mic
  signal can be estimated and subtracted before the VAD, the DSP heartbeat and
  the workers see it. Nothing does this today.
- **Why it matters:** Cancellation helps every layer at once: headcount
  embeddings, emotion windows, loudness, activity and spectral balance. It is
  the only approach that removes music *under* speech, not just music
  *instead of* speech.
- **Scope:** An adaptive echo canceller on the capture side, fed by mic and
  reference. The algorithm is a measured choice (e.g. frequency-domain NLMS in
  numpy versus a pinned library); a dependency is its own evidence event. It
  produces a **clean** stream alongside the raw one. The raw stream stays
  available, so every frame can be reconstructed and compared offline (house
  "raw is always reconstructable" rule, as for M6). The canceller runs in
  capture/DSP time with no model inference, so the heartbeat never blocks.
  **Out of scope:** the XVF3800 (M11-04), and replacing the M6 correction:
  M6 stays and measures what is left.
- **Acceptance criteria:**
  - echo return loss enhancement (ERLE) measured on music-only windows at both
    M12-01 volumes, and convergence time after play, skip and track change;
  - speech distortion checked on a speech-only control: certified
    `speech_ratio` and ECAPA embedding similarity, clean versus raw.

  All recorded in FIELD-NOTES, with no target numbers.
- **Risk notes:**
  - Laptop speakers driven hard are non-linear; residual echo is expected and
    is M12-03's job.
  - Double-talk (people talking over music) is where cancellers diverge.
    Measure it, don't assume it.
- **Effort:** L

### M12-03 — Playback-aware certification gate — REQUIRES-REVIEW — **DEFERRED 2026-10-09**

> **Deferred (founder, 2026-10-09)** on an offline survey (FIELD-NOTES 2026-10-09, night). After M12-02's
> cancellation, music-only certification is ~0 (the rap 0.345 → 0.001 of chunks), and the founder's reading
> over music certifies like their voice alone (0.755–0.888 vs 0.828–0.908). Step 1 (residual vs echo) is
> measured harmful: real speech under loud music sits at r ≈ 0 dB, so a 0 dB gate keeps only 0.23–0.51 of
> it. Step 2 (coherence) is ruled out by the same fact. **Reopened by M12-05's pre-registered rule** if,
> with cancellation on, music-only phases still certify, or headcount over vocal music is worse than over
> instrumental. Then step 3 (the classifier) is next. The charter below stands as written.
>
> **M12-05 ran 2026-11-20: the rule keeps this deferred** (FIELD-NOTES 2026-11-20). With cancellation
> on, 1a is 0.000 on all 9 music-only takes, and 1b doesn't fire at any volume.

- **Problem:** Certification is a single VAD threshold (0.5, or 0.75 during
  playback). Vocal music the VAD fully believes passes it (FIELD-NOTES
  2026-09-30, night).
- **Why it matters:** Certification is the engine's single gate (invariant 2).
  A chunk refused here is refused for headcount and emotion at once, and for
  the energy `speech_ratio` term once M12-04 lands. The README has reserved
  this seam for a music-detection gate since M2.
- **Scope:** A per-chunk "dominated by our playback" decision, applied at
  the certification point in `engine.py`. A chunk certifies only if the VAD
  passes it **and** it is not playback-dominated. Cheapest evidence first:
  1. post-cancellation residual level against the reference level;
  2. mic–reference coherence per chunk (no model);
  3. only if (1) and (2) are measured insufficient, a speech/music classifier.
     It would run on a worker thread with a latest-wins result applied at
     certification, never in the tick (invariant 3).

  A reference-free fallback for when M12-01 is off is a separate decision,
  recorded with its measurements.
  **Out of scope:** live music (M9), and changing the 0.5/0.75 thresholds.
- **Acceptance criteria:** The gate (a) replay, with the before/after table in
  FIELD-NOTES; and in the M12-05 session, certified `speech_ratio` during
  music-only phases and the headcount distribution against ground truth during
  talk-over-music phases, with no target numbers. Frames carry the gate's
  per-window decision as an additive field, so its effect is reconstructable
  offline.
- **Risk notes:** Over-gating is the opposite failure, as M5 measured at 93 %
  volume: "the system's problem was blindness, not phantoms". If the gate
  refuses real speech under loud music, the room goes stale. Staleness
  semantics (invariant 5) hold either way: silence holds, it never reads as
  empty.
- **Effort:** M

### M12-04 — Playback-clean energy — REQUIRES-REVIEW

- **Problem:** `energy_score` blends loudness (0.30), onset activity (0.20),
  certified `speech_ratio` (0.25) and arousal (0.25). During playback the first
  three are measured on room-plus-music audio, and the energy trend steers the
  mapper's `energy_action` whenever the arousal trend is flat. The DJ can read
  its own output as the room's energy.
- **Why it matters:** Energy is the axis the DJ moves. A feedback loop through
  its own music is the failure the founder named on 2026-09-30.
- **Scope:** During playback, compute loudness, activity and spectral balance
  on the M12-02 clean stream, and the `speech_ratio` term from M12-03's
  certification. RoomState carries the clean values as **new fields** beside
  the existing ones (additive schema; corpus records bump `schema_version` per
  invariant 9). The mapper's trend input switches to the clean energy only
  after the M12-05 measurement supports it. **Out of scope:** reweighting
  `energy_score`, which is a calibration event of its own.
- **Acceptance criteria:** In the M12-05 session, the raw-versus-clean energy
  difference between matched music-on and music-off phases with the same
  talk, recorded in FIELD-NOTES. The `tuning_report.py` audit passes on the
  new schema.
- **Status (2026-11-20):** the clean fields shipped (`44e1b26`). The M12-05
  rule's outcome is **SWITCH** (FIELD-NOTES 2026-11-20): 2b holds on all 12
  takes, and 2a holds on S-VS-Ib by a thin margin (0.233 vs 0.20), not on
  G-VS-I. **Remaining:** the mapper-only diff (read `clean_trend` when
  present), reviewed, before M12 merges.
- **Effort:** M

### M12-05 — Evaluation protocol: paired live session on JPad — REQUIRES-REVIEW

- **Problem:** Every M12 claim is about a live room. The only evidence today
  is one session recorded without a reference channel.
- **Scope:** A pre-registered run sheet (written by an agent, run by a human,
  never started by an agent):
  - **Phases:** speech-only control; music-only (nobody talking); talk over
    vocal hip-hop; talk over instrumental; talk over jazz. Each at 32 % and
    75 % Windows volume, ≥ 3 minutes per phase.
  - **Occupancy:** 1 and ≥ 3, called out live and logged against the wall
    clock as on 2026-09-30.
  - **Captures:** consent-gated mic + reference recording, so every phase
    replays offline with M12-02/03 on and off.
  - **Decision rule:** pre-registered, for whether the mapper's trend moves to
    clean energy (M12-04) and whether M12-03 needs the classifier step.
- **Acceptance criteria:** The run sheet is approved before the session; the
  session is run once; FIELD-NOTES records each phase's measurements and the
  decision rule's outcome.
- **Status: RUN 2026-11-20** (FIELD-NOTES 2026-11-20). The run sheet was
  signed 2026-10-11 and run once, Block S and Block G (4 people) on one day.
  The outcomes: M12-03 STAYS DEFERRED, 1c FILE (M12-07), mapper SWITCH
  (M12-04).
- **Effort:** M

### M12-06 — Replace the high-band dominance proxy with a reference-based dominance — REQUIRES-REVIEW

- **Problem:** The dominance ladder (FIELD-NOTES 2026-10-09, evening)
  came out **outcome C**: on JPad's built-in array, the high-band *share*
  can't separate speech from speech over music. No knot pair keeps
  speech-only controls ≤ 5 % bankable while keeping every 76 % mix take
  ≤ 10 % clean. The mellow track reads clean almost everywhere, and
  Atmos alone moves the share 4×. The signed rule requires filing this
  item.
- **Why it matters:** `dominance()` scales the M6 correction and decides
  clean-vs-mixed for the clean baseline. A proxy that can't tell the two
  apart corrects too little on mellow music and banks pull samples from
  the wrong windows.
- **Scope:** Once M12-01c (`ReferenceSource`) exists, estimate playback
  dominance per window from the mic and the reference, for example
  coherence, or the energy fraction a fitted reference explains, in place
  of `spectral_balance.high`. It feeds the same `dominance` input of the
  music-aware corrector (`src/sensing/music_aware.py`), so M6's estimator
  is unchanged. Without a reference (feature off), behavior is today's.
  **Out of scope:** retuning `LO`/`HI` (outcome C forbids it), and the M6
  estimator itself.
- **Acceptance criteria:** Rerun the ladder's analysis
  (`scripts/analyze_dominance_wav.py`, extended to the new estimator) on
  the 2026-10-09 captures, which carry references, and apply the same
  signed decision rule. Record the outcome in FIELD-NOTES. No target
  numbers.
- **Risk notes:** The reference is pre-volume (FIELD-NOTES 2026-10-09):
  level must come from the mic-vs-reference fit, not the reference
  alone. Alignment steps of 15–30 ms occur; estimate per window, not
  with a fixed delay.
- **Effort:** M

### M12-07 — Phantom count over RTR's own playback with cancellation on — REQUIRES-REVIEW

> **Carried past M12 (founder, 2026-11-20).** Filed by M12-05 Rule 1c; it does not block M12's merge.

- **Problem:** With the M12-02 canceller locked, one person reading at a taped
  0.6 m over RTR's playback still reads `pair` (sometimes `3`) for a large
  share of headcount updates. M12-05 Rule 1c fired on three days:
  - the 2026-10-09 ladder: `solo` 0.20–0.50 (FIELD-NOTES 2026-10-11, later);
  - 2026-10-26: 8 of 9 takes, 0.59–0.84;
  - 2026-11-20 (gate (b)): 7 of 9 takes, 0.28–0.84.

  Vocal hip-hop at 66 % is the worst take on both session days (0.21, 0.28).
  Jazz at 32 % is clean on both. The live dashboard on 2026-11-23 (founder alone at ~1.5 m, vocal hip-hop,
  32/66 %) showed the same: 7 of 10 selection cells `pair`, with raw bucket-3 updates during *TWIST & TURN*
  (FIELD-NOTES 2026-11-23, finding 5).
- **Why it matters:** Phantom speakers inflate the headcount bucket the
  mapper uses for crowd weight. That's the opposite of the accepted trade
  ("undercounting beats phantom crowds"), and it's caused by the system's own
  output.
- **Scope:** Diagnose before changing anything. The leading hypothesis is
  residual music after cancellation: the 10-26 check measured music-only
  echo reduction of 10–15 dB, leaving the residual 2–6 dB under the voice at
  66/76 %. The residual enters the ECAPA buffer as a second cluster. The
  diagnosis can run offline on the 2026-11-20 and 2026-10-26 Block S
  captures, which carry references. Measure, per locked mix take:
  - the residual-to-speech ratio;
  - the cluster that the non-solo updates add (whether it is the residual).

  Candidate remedies, each a calibration event or a semantics change: a
  residual-aware headcount gate (it slots into the engine's certification
  point, invariant 2); a stronger canceller (post-filter / residual echo
  suppression); or reopening M12-03 step 3 for headcount only.
  **Out of scope:** the cluster threshold (0.70, measured; CLAUDE.md
  forbids lowering it for this) and the rescue flag.
- **Acceptance criteria:** A measurement protocol on the existing captures
  that attributes (or fails to attribute) the non-solo updates to the
  residual, recorded in FIELD-NOTES, then a proposal with its own
  pre-registered rule. No target numbers.
- **Risk notes:** Real conversation over music (Block G) already
  undercounts four people. A remedy that suppresses clusters near the
  residual could deepen that, so the protocol must report Block G alongside
  Block S.
- **Effort:** M

### M12-08 — Canceller: a re-lock lag change ≥ the filter length crashes `MdfFilter._shift` — REQUIRES-REVIEW

> **Carried past M12 (founder, 2026-11-20).** Found by the gate (b) analysis; it does not block M12's merge.
>
> **Fixed 2026-11-21** on `m12-08-relock-shift-guard` (FIELD-NOTES 2026-11-21): a re-lock across the whole
> filter resets, and `_shift` is safe for any size. The acceptance criteria below are met: the new tests pass,
> the reproduction take completes, and the 2026-11-20 replay and gate (a)'s harness are unchanged.

- **Problem:** `aec.MdfFilter._shift(taps)` assumes `|taps|` is less than
  the filter length (`PARTITIONS` × `BLOCK` = 13 × 256 = 3,328 taps, 208 ms
  at 16 kHz). `_choose_on_relock` (and `StreamingCanceller.process` on a
  "shift" choice) calls it with the lag change. `DelayTracker` can re-lock
  anywhere within `MAX_LAG_S` = 0.6 s, so any jump over 208 ms raises
  `ValueError: could not broadcast input array from shape (N,) into shape
  (0,)`. The negative branch fails the same way.
- **Reproduction:** `data/captures/m12s-20261120-G-MX-I76-refglitch.{wav,ref.wav}`
  (local, kept for this item). Its reference had 88 WASAPI "data
  discontinuity" warnings and 18 timing steps (11–101 ms, net +407 ms).
  `aec.cancel(mic, ref)` raises on it (FIELD-NOTES 2026-11-20, finding 4).
- **Why it matters:** Live, `CleanSource._run` catches the exception, and the
  engine falls back to raw for the rest of the session (`_fall_back_to_raw`).
  The heartbeat is safe and the degradation is honest (invariant 7), but
  **one bad reference glitch silently ends cancellation for the night.**
  Today the only trace is a log line and `clean.status == "failed"`.
- **Scope:** In `_shift`, a shift of `|taps|` ≥ the filter length zeroes the
  filter. Equivalently, `_choose_on_relock` returns "reset" when the lag
  change exceeds the filter length, since nothing learned survives such a
  shift. Add an offline test that drives a lag jump > 208 ms through
  `StreamingCanceller` and asserts a reset rather than an exception, plus the
  same on the reproduction take. **Out of scope:** the root cause of the
  WASAPI discontinuities (load on the laptop; tracked by observation) and
  any change to re-lock thresholds.
- **Acceptance criteria:** The new tests pass, the suite stays offline and
  fast, and replaying the reproduction take completes with the re-lock
  logged as a reset. Gate (a)'s harness and the 2026-11-20 session replay
  reproduce unchanged on every other take (the change is reached only on a
  path that crashes today).
- **Effort:** S


### M12-09 — Live playback cancellation doesn't remove the music (blocks cancellation-by-default) — REQUIRES-REVIEW

> **Filed 2026-11-21** from the cancellation-default live check (FIELD-NOTES 2026-11-21, night). It blocks
> `cancel-on-by-default` (`4a1903b`, not merged), and is carried past M12 like M12-07/08.
>
> **2026-11-23 diagnostics session (FIELD-NOTES 2026-11-23), not yet attributed.** With the founder alone at
> ~1.5 m, the live canceller removed 6.5 dB (32 %) and 7.6 dB (66 %) median while they read. Lost reference
> audio was 0–20 ms per phase, so dropouts are ruled out *in that condition*. Two new facts:
> (a) for ~90 s after first lock, the reduction was negative at a steady lag with rollbacks climbing (a filter
> carried through three "shift" re-locks);
> (b) **the diagnostic clip's reference is 97 % zeros**: `_observe_block` reads the reference at lag 0, ahead
> of the loopback's head, so the offline comparison failed, and the logged `reference: … dBFS` is unreliable.
> Next: fix the clip read on `m12-09-diagnostics` (read the reference far enough behind the head), then a
> session in the 11-21 condition (several people talking) with a working clip.
>
> **2026-12-10 group session (FIELD-NOTES 2026-12-10), run sheet `docs/LIVE-SESSION-M12-09-GROUP.md`:
> R4 (not reproduced) and R3 (reference slips) hold; R1, R2, R5 do not.** Four people talking at ~1.5 m, 32 %,
> cancellation on, on battery with apps open. Over 65 talk windows of the 660 s clip, live and offline
> `cancel()` music reduction were both 18.2 dB median (offline − live 0.0 dB, max 0.3); clean louder than the
> mic in 3 %. Frames: G1 raw − clean 2.7 dB, 3 % clean louder (11-21: 0.1–0.5 dB, 31 %). Slips: 3 live
> re-locks and 6 data discontinuities in the clip, each costing ~10–20 s. Group talk does not by itself defeat
> the live canceller, and the dropout hypothesis is not supported as 11-21's cause in this condition.
> Clean-louder windows occur at abrupt reference changes (song skips) and quiet passages, live and offline
> alike. Next: compare 11-21's frames with this session's (do its clean-louder frames cluster at track
> changes?), then the founder's decision on a fix proposal. `cancel-on-by-default` stays parked.
>
> **11-21 check (same night, offline; FIELD-NOTES 2026-12-10 addendum): 11-21 is not attributable from
> what survives.** Its frames were never saved. The canceller code is unchanged since its build (`aec.py`
> identical to `4a1903b`); track changes can explain ≤ 10 % of its frames against 31 % clean louder; its
> dropout rate (~2.3 / min) is close to tonight's (1.8 / min). Tonight every slip recovered within ~10–30 s,
> including a 12-warning burst that moved the lag ~210 ms. The `lost=` estimate read *negative* through that
> burst, so it under-counts slips; the lag change is the measure. Open question: does a slip ever fail to
> recover within ~30 s? The 10 s canceller log lines answer that from any long cancellation-on session.
>
> **2026-12-18 long run (FIELD-NOTES 2026-12-18), run sheet `docs/LIVE-SESSION-M12-09-LONG.md`:
> inconclusive (founder, 2026-12-19): coverage 268 of 270 music reports, and the run wasn't executed as
> specified; data kept, long run to be repeated.** 4 people at ~1.5 m, 32 %, mic input 44 % (12-10: 34 %), Atmos on,
> plugged in, cancellation on.
> **One unrecovered run lasted 22 minutes** (23:08:34–23:30:14, median −15.3 dB, min −30.6; frames 100 % clean
> louder over 23:10–23:30). It began after RTR's own pick crossed into a quiet Mozart Adagio (−24 dB on that
> report: the M12-10 mechanism), held at one lag with **no slip, re-lock or dropout** for 19 minutes, and deepened
> while the music was loud. It ended only when a 25-warning dropout burst forced three resets. Three more runs
> (70, 70, 80 s); first locks 70 s and 10 s; bad reports 88 % (launch A) and 45 % (B2) against 8 % on 12-10.
> Slips are not what keeps the canceller wrong; tonight a slip was the only thing that fixed it. A persistent
> inflated filter is a credible, unproven mechanism for 11-21. `cancel-on-by-default` stays parked.

- **Problem:** In the live dashboard (`CleanSource` on the real mic and the
  WASAPI loopback), the clean stream was only 0.1–0.5 dB quieter than raw
  while music played (median), and **louder than raw in 31 % of frames**.
  Offline `aec.cancel` on the 2026-11-20 Block G takes (same room and spot,
  32 %, 4 people at ~1.5 m) removes 2.3–3.5 dB. The live reference logged
  ~35 + ~60 "data discontinuity" warnings in two launches. The 2026-11-20
  captures, with no models running, had 0–2 per take.
- **Leading hypothesis (unconfirmed):** under the dashboard's model load,
  the loopback drops audio. `ReferenceSource` writes only what it receives,
  so every dropout permanently shifts the reference against the mic, and
  the canceller spends much of its time re-locking and re-converging. A
  misaligned filter adds energy instead of removing it.
- **Why it matters:** Cancellation-by-default would publish `clean` frames
  that aren't clean. Under vocal music, five people read `solo` in every
  frame: the 2026-09-30 mechanism M12 exists to remove.
- **Scope:** Diagnose first (`docs/M12-09-PLAN.md`), with no change to
  published values:
  - log the live canceller's state;
  - estimate the reference's lost samples;
  - an opt-in short clip of raw + clean + reference, to compare live with
    offline `cancel()` on the same audio.

  Then a fix proposal on the evidence, e.g. padding reference gaps to keep
  the clock, re-aligning on drift, or reducing the load that causes the
  dropouts.
- **Acceptance criteria:** A founder-run live session with the diagnostics
  either attributes the ineffectiveness (dropouts, misalignment, double
  talk, or something else) or rules the hypothesis out, recorded in
  FIELD-NOTES. Then any fix is re-checked by the D3 live-check protocol in
  `docs/M12-CANCEL-DEFAULT-PLAN.md`, with an added criterion: raw − clean
  during music within run-to-run variance of offline `cancel()` on a clip
  of the same session. No target numbers.
- **Effort:** M

### M12-10 — Canceller: clean louder than the mic at song changes — REQUIRES-REVIEW

> **Filed 2026-12-11** from the M12-09 group session (FIELD-NOTES 2026-12-10). Plan: `docs/M12-10-PLAN.md`
> (plan and D1–D4 approved by the founder, 2026-12-11).
>
> **Step 1 done 2026-12-11 (FIELD-NOTES 2026-12-11, offline): the plan's leading hypothesis is ruled out.** The
> cause is a **near-silent reference under talk**: `_pxx` falls ~37 dB, the coherence gate closes only ~13–17 dB,
> and `reg` has no floor, so the step runs at ~100× normal and the filter inflates 15–150× (+25 dB on the
> music's return). Exact silence is safe; slips are secondary. Proposed step 2: floor the normaliser at a
> fraction of the long-term reference power (plan amendment), approved by the founder 2026-12-11.
>
> **Live persistence, 2026-12-18 (FIELD-NOTES 2026-12-18, M12-09 long run): the blow-up does not wear off.** After
> a loud → quiet change under talk (RTR's own pick of a Mozart Adagio), the live canceller stayed locked at one lag
> with its output 11–30 dB louder than its input for 22 minutes, without a slip, and recovered only when a dropout
> burst reset it. Proposed (needs the founder's approval as a plan amendment): check step 2 against persistence (a
> long quiet stretch under talk), not only the transient's peak; this session has no clip, so that check would be
> offline-synthetic or a new clip session.

- **Problem:** For ~10–20 s after some song changes, the canceller's output
  is far louder than its input. On 2026-12-10 the live log read **−14.6 dB**
  (22:47:40, the skips from loud hip-hop to quiet classical and back) and
  **−17.0 dB** (23:01:20, pop to a quiet jazz piano trio) over 10 s. The
  frames read down to −8.7 and −8.3 dB raw − clean. Offline `cancel()`
  reproduces it on the same clip, so it's the algorithm, not the live path.
  The 23:01:18 case had **no lag change, re-lock or dropout**, so a
  reference slip isn't the only cause. Both cases were loud → much quieter
  material; the two changes between similar loud tracks had none.
- **Leading hypothesis (unconfirmed):** `MdfFilter.process` normalises the
  step by the power of only the newest reference block (`_pxx`, τ ≈
  150 ms), while the gradient uses all 13 partitions (208 ms). At a
  loud → quiet change, the step grows on loud past spectra and the filter
  inflates; `reg` is relative to `_pxx`, so there's no floor. The
  divergence guard needs 32 consecutive divergent blocks, which talk breaks
  up (1 rollback in the 660 s clip).
- **Why it matters:** RTR changes songs every few minutes. Each transient
  hands emotion and headcount a stream that is louder and less like the
  room than raw. If an inflated filter persists under heavy talk, it is
  also a candidate for 2026-11-21's minutes of clean-louder frames
  (unproven; M12-09).
- **Scope:** Step 1, offline diagnosis on the 2026-12-10 clip and synthetic
  transitions, with no change to `aec.py`. Step 2, the fix chosen on that
  evidence: partition-summed normalisation with an absolute floor (F1); a
  guard that counts fluctuating divergence (F2); a "never louder" output
  fallback only if needed (F3). **Out of scope:** reference slips in
  general (M12-09), re-lock thresholds, `PARTITIONS`, `MU`.
- **Acceptance criteria:** The plan's measurement protocol. On the
  2026-11-20 and 2026-10-09 regression takes, music and energy reduction
  medians are within 1.2 dB of the current code and the clean-louder share
  is not higher. At every transition in the clip and the synthetic cases,
  clean-louder seconds and peak excess are lower than the current code
  (reported; no target value). Gate (a)'s harness and the 2026-11-20
  session replay reproduce. A `bench_headcount.py --fallback --cancel` row
  is within run-to-run variance of gate (c). New tests fail on the current
  code first. Then the D3 live check covers the fix before any
  cancellation-by-default decision.
- **Effort:** M

---

## M13 — Honest layers: what headcount, emotion and energy publish

> **Filed 2026-12-24** from the layer review (FIELD-NOTES 2026-12-24), at the founder's request. The milestone
> name, and its place relative to M9, are the founder's call. It doesn't block, and isn't blocked by, the M12-09
> long-run re-run or M12-10 step 2: everything below starts offline.

**Charter.** M12 works on what reaches the layers. This is about what the layers
say once it does: a guess published as a count, a confidence that runs
backwards, an energy term that carries almost nothing, and an emotion input that
includes the pauses. Every item changes published values, so each is
REQUIRES-REVIEW (plan and diff). **Gate:** to be set with the founder once
M13-02's measurement is in.

### M13-01 — Say when the headcount is a fallback — REQUIRES-REVIEW

> **Plan approved 2026-12-24 (founder, D1–D4 as recommended); built and diff approved the same day. Not seen live yet.**

- **Problem:** When no voice cluster passes the min-mass floor, the estimator
  returns 1, published as `solo` with no sign that nothing was counted. In the
  12-10 group session that was 73 % of fresh `solo` frames, at 0.66 median
  confidence.
- **Why it matters:** Invariant 5 (honest uncertainty). A person, the corpus and
  the mapper can't tell "one voice" from "couldn't tell".
- **Scope:** `docs/M13-01-PLAN.md`: an additive `headcount_basis` field and its
  dashboard wording. **Out of scope:** the bucket, the confidence formula, the
  mapper, the 0.70 threshold, the 0.10 floor, the rescue flag.
- **Acceptance criteria:** the plan's verification section.
- **Risk notes:** Lowering fallback confidence under the mapper's guard looks
  like the simple fix, and cuts 12-10's rulebook recommendations from 30 to 13.
- **Effort:** S

### M13-02 — Is "alone or not" measurable from voice spread? — REQUIRES-REVIEW (protocol)

> **Protocol approved 2026-12-24 (`docs/M13-02-PLAN.md`, founder D1–D5 as recommended).
> Stage 1 run the same day: go, cut fixed at 0.8913 (FIELD-NOTES, M13-02 entry). Stage 2 needs new voices: run sheet
> `docs/LIVE-SESSION-M13-02-STAGE2.md`, in visits of one or two guests, separate from the M12-09 re-run (founder).** It
> replaces the median below with the upper quartile: with two people, at most half the segment pairs join different voices.

- **Problem:** Median pair distance between non-overlapping voice segments
  separates one person (0.48–0.73) from four (0.75–0.96) on JPad, but rests on
  one solo voice and one group, with a 0.02 margin over vocal music. On the
  07-15 recording, minutes that were probably solo read 0.70–0.87.
- **Why it matters:** It is the candidate for what a fallback reading should
  say, and for M12-07's phantom pairs, which move the same statistic.
- **Scope:** A measurement protocol with a pre-registered pass rule, then the
  measurement. First on every existing JPad capture (`scripts/layer_review_survey.py
  distance`), then on new solo takes of other voices and on pairs, recorded by
  the founder under the recording policy. **Out of scope:** publishing anything
  from it, and counting beyond "alone or not".
- **Acceptance criteria:** Protocol and rule approved before new takes are
  analysed; the result recorded in FIELD-NOTES either way. No target numbers.
- **Risk notes:** 2026-07-15 shelved the rescue because one voice's scatter
  overlapped distinct voices. This is a different statistic (the whole buffer's
  median, not one fragment's centroid), but the same failure is possible.
- **Effort:** M

### M13-03 — Emotion on certified speech only — REQUIRES-REVIEW

> **CLOSED 2026-12-24 (founder): the emotion input stays the whole window.** Measured in FIELD-NOTES, M13-03 entry. Pauses pull valence and arousal down on 19 of 19 takes, but
> speech-only input fails the third part of the rule set in advance (it scatters slightly more). By the rule: no change
> plan. Takes with known mood would reopen it.

- **Problem:** The model mean-pools the whole 5 s window, pauses included. Room
  tone added to the same speech moved valence by −0.14 on one take (clear of its
  spread), −0.16 on another (not clear) and +0.04 on a third.
- **Why it matters:** The valence bands sit at ±0.25, so talk rhythm can pick
  the genre.
- **Scope:** Offline first: over all no-music captures, how much V/A depends on
  the window's speech share, shipped input versus the engine's certified chunks
  (invariant 2: the engine's mask, never a second VAD). Then a plan, if the
  measurement supports one. **Out of scope:** the model, the bands, the EMAs.
- **Acceptance criteria:** The dependence measured per take with its spread and
  recorded in FIELD-NOTES; a decision to change or leave the input.
- **Risk notes:** M6's track signatures, clean baseline and super-additivity
  ratios were measured on whole windows. Changing the input invalidates them, so
  a change needs new signature files and an M6 re-check. Joined speech chunks
  also contain splices the model wasn't trained on. There is no valence ground
  truth, so this can show consistency, not correctness.
- **Effort:** M

### M13-04 — The activity term in `energy_score` — REQUIRES-REVIEW

> **Compared 2026-12-24 (`docs/M13-04-PLAN.md`; FIELD-NOTES, M13-04 entry). Both replacements fail; the rule's outcome
> is to drop the term.** Built from
> `docs/M13-04-DROP-PLAN.md`; founder approved plan and diff the same day. Not seen live yet.

- **Problem:** Onset density reads 2.00 on white noise and 1.60 on four people
  talking, because its threshold adapts to each window. It holds 0.20 of the
  energy weight.
- **Why it matters:** Energy's trend steers the DJ when arousal is flat, and
  M9's live-performance view plans to lean on activity.
- **Scope:** Offline: candidate measures against labelled captures (reading,
  animated talk, four people, music alone, noise, silence), including dropping
  the term. Then a plan. **Out of scope:** the other three weights except as the
  renormalisation that dropping a term forces.
- **Acceptance criteria:** A pre-registered comparison recorded in FIELD-NOTES,
  with the effect on `energy`, `trend` and `clean_trend` over the logged sessions
  and the M12-05 volume-step takes.
- **Risk notes:** A calibration event: the 0.10 / min trend threshold and M12-05's
  Rule 2 were both measured with this term in.
- **Effort:** M

---

## M9 — Stage-ready: the live-performance demo

**Charter.** M9 proves RTR can run a 60+ minute live-music event and hand the
musician a shareable artifact at the end. This requires facing an uncomfortable
fact head-on: the engine is *speech*-gated by design (README architecture §2), so
during instrumental/sung performance the emotion and headcount layers will be
mostly stale and the "visible response" must come from the always-on DSP
heartbeat (loudness, activity, spectral balance, energy, trend) — and live music
arrives at the mic with `playback_active=false`, so none of the M6 contamination
machinery applies. M9 therefore measures how the engine actually reads a live
performer before building the presentation on top. **Gate:** a full dress
rehearsal — 60+ continuous minutes of live/loud music on JPad, dashboard
visibly tracking throughout, zero unhandled exceptions, memory/CPU flat per the
soak protocol, ending with a one-command export of the session's energy-curve
artifact; runbook followed end-to-end by a human who did not write it.

**Sequenced after M12** (founder direction, 2026-09-30): RTR's own playback
is handled before live musicians. M12's playback cancellation and gate apply
only to RTR's own playback; live music still arrives with
`playback_active=false`, as this charter says.

### M9-01 — Session recorder: full-session RoomState log from the dashboard — REQUIRES-REVIEW

- **Problem:** The dashboard keeps only ~10 minutes of frames
  (`history_maxlen`, src/dashboard/__main__.py:112) and, unlike the CLI
  (`--jsonl`, src/sensing/__main__.py:76), never persists frames. A 60-minute
  energy curve has no data source.
- **Why it matters:** Demo goal 1 directly: no session log → no exportable
  artifact. Also gives soak runs (M9-05) their evidence stream.
- **Scope:** `src/dashboard/__main__.py` (wire an additional consumer),
  reusing `src/sensing/consumers/jsonl.py` (JsonlWriter) unchanged if possible;
  a new env var `RTR_DASHBOARD_SESSION_LOG_DIR` (default `data/sessions/`,
  gitignored — confirm `data/*` ignore covers it) writing
  `data/sessions/YYYY-MM-DD-HHMMSS.jsonl` per process start; document in
  `.env.example`. Record the *frame* the bridge publishes if cheap, else raw
  `RoomState.to_dict()` — state which, in the file header line. **Out of
  scope:** the engine; the bridge's websocket path; any UI; retention/rotation
  policy (one file per session is fine).
- **Acceptance criteria:**
  - New test: dashboard-style wiring with a synthetic source writes ≥ N lines
    for N ticks; each line round-trips `json.loads` and contains `timestamp`,
    `loudness_dbfs`, `energy`, `trend`.
  - A 2-minute live synth-source run produces a file whose line count matches
    tick count ±1, appended (never truncated) across a restart into the same
    day.
  - Writer failure (disk full, permission) is logged and never takes down the
    engine tick — test with a consumer whose write raises (the engine's
    consumer isolation, engine.py:162–166, is the mechanism; assert it holds
    for this consumer).
- **Risk notes:** Do not buffer frames in memory for the session duration —
  append per tick with line buffering (JsonlWriter already does,
  `buffering=1`). One file handle for the whole session; do not reopen per
  frame. REQUIRES-REVIEW: this creates a new always-on capture of room-derived
  data (privacy-adjacent, same class as annotations/overrides) — a human must
  approve the default-on/off decision; recommend default **off**, enabled in
  the demo runbook.
- **Effort:** S

### M9-02 — Energy-curve export artifact

- **Problem:** No exporter exists. The demo must end with a shareable artifact
  of the session's energy over time.
- **Why it matters:** Demo goal 1 — it is the closing moment of the event.
- **Scope:** New `scripts/energy_curve.py`: reads a session JSONL (M9-01
  format), renders a **self-contained** SVG or single-file HTML — energy curve
  over wall-clock time, loudness as a secondary trace, trend
  rising/falling shading, session start/end and duration in the title; input
  path + output path as CLI args. New `tests/test_energy_curve.py` with a
  synthetic JSONL fixture. **Out of scope:** the dashboard UI (no export
  button this milestone — a terminal command is acceptable for the gate);
  external chart libraries beyond what's already vendored (self-contained
  output, no CDN references); PNG rasterization.
- **Acceptance criteria:**
  - `python scripts/energy_curve.py data/sessions/X.jsonl out.svg` on a
    60-minute synthetic fixture (18k lines) completes in < 10 s and produces a
    file that opens in a browser with no network access.
  - Test: known synthetic input (energy ramp 0→1 over 100 frames) produces a
    path/polyline whose parsed coordinates are monotonic in both axes.
  - Handles gaps (engine restarts mid-session) by breaking the line, not
    interpolating across the gap — test with a fixture containing a 5-minute
    timestamp jump.
  - Malformed lines are skipped with a count reported to stderr, never a crash
    — test with a fixture containing truncated JSON lines.
- **Risk notes:** Use `timestamp` (wall clock) for the x-axis, not line index —
  ticks are not perfectly uniform and restarts create jumps. Null-valence
  frames are normal (no speech): the energy series is always present, but do
  not plot valence/arousal traces unless nulls are handled. Keep the aesthetic
  self-contained and simple; this is a keepsake, not a dashboard.
- **Effort:** M

### M9-03 — Live-performance characterization session — REQUIRES-REVIEW

- **Problem:** Unknown, and unmeasurable offline: how the engine reads a *live
  musician*. Known hazards from the field notes: sung vocals may pass VAD and
  read as a stable phantom speaker (headcount.py module docstring, "Confirmed
  live 2026-07-03" — TV dialogue counted as occupants); a hot input can push
  the crowd/babble heuristic (README M4 caution); sustained loud music will
  drag the rolling noise floor (config.py:66). None of the M6 machinery applies
  (playback_active is false for live sound).
- **Why it matters:** Demo goal 1: the performance view (M9-04) and the runbook's
  mic-gain guidance must be built on measurement, not guesses — the repo's core
  discipline.
- **Scope:** A *protocol + evidence* item, not a code item. Write the protocol
  into `docs/M9-TEST-PLAN.md` (repo convention), execute it with a human
  present, record results in `docs/FIELD-NOTES.md`. Protocol must cover, with
  the session JSONL (M9-01) captured throughout: (a) instrumental-only passage;
  (b) sung-vocals passage; (c) performer + talking audience; (d) applause;
  (e) between-song banter; at ≥ 2 mic gain settings. **Out of scope:** ANY
  tuning changes during the session — this measures; changes are follow-up
  items with their own evidence.
- **Acceptance criteria:**
  - The FIELD-NOTES entry reports, per passage: speech_ratio distribution,
    headcount bucket trajectory + crowd_weight, noise-floor drift, energy/trend
    responsiveness (does the curve visibly track the set's dynamics?).
  - An explicit written decision per hazard: phantom-speaker on vocals
    (observed or not, magnitude), babble false-fire (observed or not), with
    either "acceptable for demo as-is" or a follow-up backlog item filed with
    the measured numbers.
  - The decision of what the performance view (M9-04) shows is written down and
    justified from the measurements.
- **Risk notes:** This is a measurement protocol — it must not smuggle in
  target numbers. Do not run with playback enabled (it would confound
  contamination tagging). An autonomous agent must not execute this: it
  requires a human, a musician, and judgment about recording people
  (REQUIRES-REVIEW; also record consent for any audio captured).
- **Effort:** M (mostly human time)

### M9-04 — Performance view for the dashboard

- **Problem:** The current page (src/dashboard/static/index.html) is an
  operator's debug view — small numbers, annotation buttons, regime
  diagnostics. Nothing on it reads from across a room, and during instrumental
  passages the quadrant/headcount cards will sit stale (correctly), which looks
  broken to an audience.
- **Why it matters:** Demo goal 1: "RTR visibly responds" is this item.
- **Scope:** `src/dashboard/static/` only — either a mode toggle in
  `index.html` or a second page `perform.html` served at `/perform` (one added
  route in `src/dashboard/app.py` following the existing `FileResponse`
  pattern, app.py:58–60, plus the package-data glob in `pyproject.toml:64`
  already covers `static/*.html`). Content driven by the M9-03 decision;
  expected: large energy curve (rolling window), loudness/activity/spectral
  live elements, trend indication; staleness-honest — stale layers hidden, not
  frozen. **Out of scope:** the websocket protocol and frame schema (consume
  what exists); server-side state; the operator view's behavior.
- **Note (M13-04, 2026-12-24):** don't lean on `activity_density` here. It reads white noise, music and talk alike, and
  no longer feeds `energy`.
- **Acceptance criteria:**
  - Sequenced after M9-03; the view renders only signals M9-03 found
    responsive during performance, and the item's PR links the FIELD-NOTES
    justification.
  - Readable from 5 m on the demo machine's (JPad's) screen (subjective — human checks
    at rehearsal; the automated proxy: primary elements sized in viewport
    units, verified present in the HTML).
  - Reconnect behavior identical to the operator page (the existing
    backoff/overlay pattern, index.html:433–456).
  - `tests/test_dashboard.py` gains a smoke test asserting the route serves
    200 with `text/html`.
- **Risk notes:** Do not add per-frame DOM churn that grows unbounded over 60
  minutes — the operator page prunes `timeline`/`trail` arrays by time
  (index.html:247, 303); mirror that or the soak test will catch a browser-tab
  leak. Never invent values for stale layers to keep the screen lively; the
  repo's honesty-about-staleness principle applies to pixels too.
- **Effort:** M

### M9-05 — 60-minute soak protocol — REQUIRES-REVIEW

- **Problem:** The repo's gates measure per-hop latency, never endurance. The
  demo requires 60+ minutes; unbounded-growth candidates the audit noted as
  individually bounded (history deques, attribution caps, trend pruning,
  engine-thread disk writes — AUDIT findings 8a/8b context) have never been
  observed *together* over an hour under load.
- **Why it matters:** Demo goal 1: the failure mode "it slowed down 40 minutes
  in" is only findable this way. Also the standing monitor for AUDIT findings
  8a (engine-thread disk I/O) and 8b (post-stall VAD flood), which are
  accepted/deferred on the strength of this protocol existing.
- **Scope:** New `docs/M9-TEST-PLAN.md` section + a small observer script
  (`scripts/soak_report.py`) that post-processes a session JSONL for: tick-rate
  regularity (inter-frame timestamp deltas: count of gaps > 2× hop),
  staleness-age distributions, plus a psutil-free memory sampling method
  documented in the protocol (e.g. periodic `ps -o rss` capture to a file).
  **Out of scope:** fixing anything it finds (file follow-up items with the
  measurements); load-generation tooling beyond "play music at the mic".
- **Acceptance criteria:**
  - The protocol document specifies: duration ≥ 60 min, source = live/loud
    music at the validated mic, dashboard + one browser client connected
    throughout, measurements captured (RSS over time, tick-gap count,
    worker statuses at end), and a pass rule stated as *flat-line criteria
    measured against the session's own first 10 minutes* (evidence-first: no
    absolute MB targets).
  - `scripts/soak_report.py` run on a session JSONL prints the tick-gap count
    and staleness distributions; tested against a synthetic fixture with one
    injected 10 s gap (must report exactly one).
  - One full execution recorded in FIELD-NOTES (this doubles as the M9 gate
    rehearsal's instrumentation).
- **Risk notes:** Run on JPad, the only machine since the Mac was retired
  (2026-09-30), using the exact `.env` the demo will run. The old two-machine
  trap is gone, but its config half isn't: a session-only override can make a
  soak measure a different system from the one on stage. Browser-tab memory is part of the system under
  test — keep the performance view open the whole hour. REQUIRES-REVIEW: the
  run itself is human-supervised and involves recording a live room.
- **Effort:** M

### M9-06 — Demo-day runbook

- **Problem:** Setup knowledge lives across README sections, test plans, and
  field notes (mic permissions README:104–109, device pinning, Spotify auth,
  degraded modes). On demo day under pressure, nobody greps FIELD-NOTES.
- **Why it matters:** Demo goal 1: operational readiness is the difference
  between a demo and a debugging session with an audience.
- **Scope:** New `docs/DEMO-RUNBOOK.md`. Sections: pre-event checklist (env
  vars incl. session log on, mic permission + input-level check with the M4
  hot-mic caution, disk space, `--ticks 10` smoke); start-of-show procedure;
  in-show playbook for each failure the code can surface (`degraded` status →
  what it means/what to do, mic gone silent → the Windows stalled-stream case
  (FIELD-NOTES 2026-09-06: the stream opened cleanly, then the engine heard
  nothing for seven minutes until a restart; check the loudness readout moves),
  websocket disconnect → the auto-reconnect expectation, advisory banner →
  meaning); end-of-show export procedure (M9-02 command); rollback decisions
  (disable a layer via `--no-emotion`/`--no-headcount` rather than fight it
  live). **Out of scope:** code changes — if writing the runbook reveals a
  needed knob, file an item, don't patch inline.
- **Acceptance criteria:**
  - A human who did not write it executes it cold on the demo machine (JPad), from
    laptop-closed to dashboard-up, timed; every step either works as written
    or gets a correction commit. This execution is part of the M9 gate.
  - Every dashboard status string a user can see (`shadow`, `degraded`,
    `PLAYBACK DEGRADED`, advisory banner, stale chips) appears in the playbook
    with an action.
- **Risk notes:** Keep it to one page of checklists + one page of playbook;
  a runbook that reads like documentation won't be used mid-show. The
  degraded-Spotify path matters even though the musician performs live —
  pre/post-set ambient music is plausibly playing through RTR.
- **Effort:** S

### M9-07 — Controller: a substituted track ID jams the next-up slot for the rest of the session

> **Filed 2026-11-21** (FIELD-NOTES 2026-11-21, night, finding 2). Found during the cancellation live check;
> independent of M12.
>
> **Live check 2026-11-23 (FIELD-NOTES 2026-11-23): 2 of 3 confirmed, 1 unresolved.** *TWIST & TURN* crossed
> under a substituted ID (matched by title+duration) and earned `played_through`. *Healing* crossed by the same
> ID. The founder's third title, *It's Up*, was only ever held, never pushed. They're unsure what the line
> showed. The founder asked for a focused re-check, watching the next-up line, before `m9-07-queue-slot` merges.
>
> **Focused re-check 2026-11-23, late afternoon (FIELD-NOTES): the controller passes.** There were 6 pushes and all
> 6 played next and earned `played_through`, one under a substituted ID. The re-check found a display defect:
> a pick arriving after a push replaced the pushed track on the next-up line. That also explains *It's Up*.
> Fixed in `ce96c33`: the line shows the pushed track, plus `then: … (held)`, with an additive `held_track`
> field. The fix is not re-verified live.

- **Problem:** `PlaybackController` holds one pushed track in `_queued` and
  clears it only when the provider reports the **same ID** playing
  (`took_over` in `_observe`), or when a play targets that exact track
  (`_play_now`). The Spotify desktop client substitutes IDs (track
  relinking; "started … but the provider reports id …" in the log). On
  2026-11-21 the pushed Clarinet Concerto was requested as
  `…3cwGyOXYErgvc4XMRYdM9m` and played as `…0zhDLBmgNKFejGUkyqMsaQ`, so
  `_queued` never cleared, and `_observe` never pushed again: **one push in
  the session, against ~30 selections.** The same track then played a
  second time. Six out of six track changes from 01:47 to 02:03 ignored the
  dashboard's next-up, and Spotify ran on through the founder's last genre
  pick's playlist.
- **Why it matters:** The DJ silently stops DJing after the first
  substituted push. The dashboard's next-up (`_intent or _queued`) keeps
  changing every ~30 s, so it **looks** healthy: the founder first read it
  as "queuing properly". M9's demo depends on the DJ actually following the
  room.
- **Scope:** Treat the queued slot as crossed when the playing track
  changes away from the track that was playing at push time, which is what
  "the next-up crossed the boundary" means for an append-only queue. Or
  match on substitution (title/duration) as `_play_now`'s start verification
  already tolerates. Plus a backstop: clear a slot that has been
  outstanding for more than one full track. The dashboard's next-up should
  distinguish "held" from "pushed".
- **Acceptance criteria:** An offline test (`httpx.MockTransport`, per
  CLAUDE.md) where the provider reports a substituted ID for the pushed
  track: the next selection is pushed at the following boundary. The
  existing controller tests stay green. A live check, watching one named
  next-up title across a boundary, records the match in FIELD-NOTES.
- **Effort:** S

### M9-08 — A human pause in Spotify doesn't hold: bootstrap restarts playback — REQUIRES-REVIEW

> **Filed 2026-11-23** (FIELD-NOTES 2026-11-23, finding 4). Found in the M12-09 / M9-07 live session, phase D.

- **Problem:** `PlaybackController` treats "nothing playing" as bootstrap: a
  new non-guard recommendation starts its selection at once (module
  docstring, `_handle`). It can't tell a human pause from silence. On
  2026-11-23 the founder paused Spotify at 14:49:10 and kept reading, and
  RTR started a track at 14:49:18, 14:50:21 and 14:51:22, once per
  emission. Each was paused by hand. It stopped only when the room fell
  silent (no emissions).
- **Why it matters:** A host, or a performer at an M9 demo, can't pause RTR
  from Spotify. The only way to stop the music is to quit the dashboard
  (or go silent). It also breaks any protocol phase that needs "music
  paused, people talking". The 2026-11-23 phase D control survived only in
  pieces.
- **Scope:** A product decision first (the gentle-DJ policy is the founder's
  call), then the controller. Options:
  - (a) A pause observed while a selection RTR started is playing (the same
    track ID, `is_playing` true → false, no boundary) suppresses bootstrap
    until playback resumes or a human override arrives;
  - (b) a dashboard "hold" control that does the same, explicitly;
  - (c) both.

  Out of scope: the 403 `pause()` handling (M8-08) and anything in the
  sensing path.
- **Acceptance criteria:** An offline test (`httpx.MockTransport`):
  - the provider reports the playing track paused, then a non-guard
    recommendation arrives, and no `play` is issued;
  - a resume or a human override restores normal behavior;
  - existing bootstrap tests (nothing ever played; a track ran out into
    silence) stay green.

  Then a live check: pause in Spotify and keep talking for 2 minutes, with
  no restart, recorded in FIELD-NOTES.
- **Effort:** S

---

## M10 — A codebase a team can hold

**Charter.** M10 proves a stranger can become productive without this
conversation, the founder, or the field notes as oral history: CI enforces what
the gates used to enforce by hand, the implicit contracts (frames, env knobs,
script constants) become explicit, and the security posture is stated rather
than assumed. **Gate:** cold-onboarding evidence — on a machine that has never
built the project, a person (or agent) with only the repo goes from clone to
green `pytest` and a running synth-source dashboard using only committed docs,
with every stumble captured as a doc fix; plus CI green on a PR that
deliberately breaks a test (proving it gates).

### M10-01 — CI: test + lint on every PR

- **Problem:** No CI exists; "288 tests, 3.9 s, fully offline" is enforced only
  by discipline. The suite's offline-ness (no model downloads — AUDIT test
  section) makes CI cheap, but nothing guards it staying that way.
- **Why it matters:** Commercialization: the first thing a team needs; also
  guards the M8 invariants permanently.
- **Scope:** `.github/workflows/ci.yml`: Python 3.12 (respect the
  `>=3.12,<3.13` pin, pyproject.toml:13), `pip install -e .[dev]`, `pytest`,
  plus `ruff check` with a minimal committed `ruff.toml` (start from zero
  autofixes: rule set chosen so the current tree passes **unmodified** —
  codify, don't churn). Cache pip. **Out of scope:** reformatting the codebase;
  macOS runners (no macOS target since the Mac's retirement, 2026-09-30; the
  JPad gates are human protocols, not CI); coverage gates.
- **Acceptance criteria:**
  - CI passes on an unmodified main; a PR with a deliberately broken assertion
    fails; both runs linked in the item's closing note.
  - Wall time under 10 minutes with a warm cache (torch CPU is the long pole;
    document the measured install time).
  - A network-isolation check: the test job sets `HF_HUB_OFFLINE=1` and
    `TRANSFORMERS_OFFLINE=1`, so any future test that tries to download a model
    fails loudly in CI.
- **Risk notes:** Do not "fix" lint findings in the same PR that introduces the
  linter — config the linter to the tree, then tighten in later PRs. The torch
  pin means `pip install` needs the default PyPI CPU wheels for Linux —
  verify no `--index-url` gymnastics are required before assuming.
- **Effort:** M

### M10-02 — Config truth: wire or un-document the phantom knobs

- **Problem:** AUDIT finding 6. `Config.from_env`
  (src/sensing/config.py:175–270) never reads `vad_threshold`,
  `emotion_max_staleness_s`, `headcount_buffer_cap`, `smooth_tau_*`, or
  `trend_*`; `.env.example:29` says "horizon (seconds) and entry cap" but no
  cap variable exists. The tuning loop's contract is "apply proposals by
  editing env vars" — knobs that silently ignore the env break that contract.
- **Why it matters:** Corpus integrity (a tuning-report proposal someone
  "applies" via a nonexistent env var is a silent no-op) and commercialization
  (config that lies is the classic onboarding trap).
- **Scope:** `src/sensing/config.py`, `.env.example`. For each unwired field,
  one explicit decision: wire it (add to `from_env` + `.env.example`, following
  the existing naming pattern) or mark it code-level-only (comment on the
  dataclass field stating so, and no `.env.example` mention). At minimum, wire
  `vad_threshold` (the base certification cutoff — the playback variant already
  is wired) and fix the buffer-cap comment. **Out of scope:** changing any
  default value; MappingConfig/PlaybackConfig (audit found them consistent).
- **Acceptance criteria:**
  - New test: for every field of `Config` the test asserts it is either
    settable via its documented `RTR_*` var (set env → `from_env` reflects it)
    or its name appears in an explicit `_CODE_ONLY` allowlist in the test —
    making future drift a test failure, not an audit finding.
  - `.env.example` and `from_env` agree exactly: a test parses `.env.example`
    for `RTR_*` names and asserts each is consumed somewhere in the three
    config modules (grep-style, or via monkeypatched env round-trip).
  - Defaults unchanged: `Config()` field-for-field equal before and after.
- **Risk notes:** Wiring `vad_threshold` changes no behavior at default but
  creates a new live-tunable with corpus implications — the boundaries
  snapshot in Recommendations does NOT include sensing-layer knobs; note in
  the field comment that changing it mid-corpus is a calibration event to be
  logged in FIELD-NOTES (evidence-first culture; do not silently invite
  drive-by tuning).
- **Effort:** S

### M10-03 — CSRF guard on the label/override endpoints

- **Problem:** AUDIT finding 7. `/annotations` and `/overrides` accept
  unauthenticated POSTs and Starlette parses JSON regardless of content type;
  a malicious page in the same browser can inject fake labels or skip tracks
  on localhost (src/dashboard/app.py:82–139).
- **Why it matters:** Corpus integrity — the corpus is the product's learning
  substrate and everything else in the repo protects it; and
  commercialization — "unauthenticated localhost API" needs to be a stated,
  bounded posture.
- **Scope:** `src/dashboard/app.py` (require a custom header, e.g.
  `X-RTR-Client: dashboard`, on the two POST endpoints — its mere presence
  forces a CORS preflight cross-origin, which fails absent CORS middleware),
  `src/dashboard/static/index.html` (+ perform view) fetch calls, tests.
  **Out of scope:** authentication/tokens/sessions (out of proportion for a
  localhost tool); CORS middleware (its absence is the mechanism); the GET
  endpoints and websocket.
- **Acceptance criteria:**
  - Test: POST without the header → 403, and **no** record file is written
    (assert the day file is absent/unchanged — the label must not be captured
    before rejection).
  - Test: POST with the header behaves exactly as today (existing tests
    updated mechanically to send it).
  - A short "security posture" paragraph added to README's dashboard section:
    localhost-only binding, header-gated writes, and the explicit statement
    that `--host 0.0.0.0` is unsupported-at-your-own-risk.
- **Risk notes:** The header check must run **before** `build_record`/
  `note_tap` — the capture-before-action ordering (app.py:96 docstring) is
  about provider failures, not unauthenticated writes; do not "bank the label
  first" here. Don't break `curl` workflows in the test plans — update any doc
  that shows a raw POST (grep `docs/` for `/annotations`).
- **Effort:** S

### M10-04 — Frame schema: make the second contract explicit

- **Problem:** AUDIT hygiene note. The websocket frame (`RoomState.to_dict()` +
  bridge extras, src/dashboard/bridge.py:163–245) is consumed by two HTML
  views, stamped into annotation/override records, and parsed by
  `scripts/tuning_report.py` — but unlike the records (which carry
  `schema_version`), the frame itself is an untyped dict with no version. The
  extras list doubled across M4–M7.
- **Why it matters:** Commercialization: this is the contract a team's
  frontend/data people will build against; corpus integrity: record `state`
  blocks are frames, so frame drift is silent corpus schema drift.
- **Scope:** New `src/dashboard/frames.py` (or section in `bridge.py`): a
  TypedDict (or dataclass) enumerating every frame key with types and
  provenance comments (RoomState field vs engine extra vs playback extra), a
  `FRAME_SCHEMA_VERSION` stamped into each state frame, and a test that
  constructs a frame via the real bridge path and asserts its key set equals
  the schema's. Bump record `SCHEMA_VERSION` **only if** adding the frame
  version key changes record contents (it will — records embed frames; handle
  per risk note). **Out of scope:** changing/removing any existing key;
  runtime validation (a test-time contract is enough at this scale);
  tuning_report parsing changes beyond tolerating the new key.
- **Acceptance criteria:**
  - Test: `DashboardBridge.on_state` output with a full-featured fake engine
    and playback yields exactly the schema's keys — a new key added anywhere
    without updating the schema fails CI.
  - `scripts/tuning_report.py` runs unchanged against both an old recorded
    day file (pre-key) and a newly generated one — proven with fixtures in
    `tests/test_tuning_report.py`.
  - The schema module's docstring states the compatibility rule (additive
    keys only; removals/renames require a version bump and a tuning_report
    audit).
- **Risk notes:** The trap is the corpus: annotation/override `state` blocks
  are tap-time frames sent from the browser, so the new key flows into
  records; the tuning report and presence retro-filter must be verified
  key-agnostic (they access by name, but prove it with the old-fixture test,
  don't assume). Do not let the TypedDict drift from `RoomState` — derive the
  RoomState portion programmatically from `dataclasses.fields(RoomState)` in
  the test rather than hand-copying names.
- **Effort:** M

### M10-05 — Single source of truth for replay constants and the presence criterion

- **Problem:** AUDIT hygiene note. `scripts/m7_replay_session.py` hardcodes
  `WINDOW_S, HOP_S, HC_INTERVAL_S, VAD_THR` that must mirror the engine, and
  `scripts/tuning_report.py` mirrors the presence criterion with a
  "keep the two in sync" docstring (src/dashboard/presence.py:31–33,
  tuning_report.py `assess_presence_retro`). Replay fidelity — the backbone of
  the repo's offline-evidence method — currently depends on manual sync.
- **Why it matters:** Corpus integrity: an out-of-sync replay produces
  confident wrong evidence, the worst failure mode this repo has; the M7 gate's
  own credibility rests on `m7_replay_session.py` being "engine-matched".
- **Scope:** Scripts import from `src/` (they already `sys.path.insert` —
  tts_harness.py:35): replay constants come from `sensing.config.Config()`
  defaults; `tuning_report` imports `assess_presence` from
  `dashboard.presence` for the shared arithmetic, keeping only the
  retro-specific record-unpacking local. Touch:
  `scripts/m7_replay_session.py`, `scripts/tuning_report.py`,
  `scripts/tts_harness.py` (constants only). **Out of scope:** changing any
  constant's value; restructuring the scripts; the harness's energy-mask
  design (documented as deliberately different from the engine —
  m7_replay_session.py docstring).
- **Acceptance criteria:**
  - `grep -n "WINDOW_S\s*=\|HOP_S\s*=\|VAD_THR\s*=" scripts/` shows only
    assignments *from* `Config` defaults, none literal.
  - `tests/test_tuning_report.py` presence tests pass unmodified, and a new
    test asserts `tuning_report`'s retro assessment delegates to
    `dashboard.presence.assess_presence` (e.g. monkeypatch it and observe the
    call).
  - `m7_replay_session.py` re-run on the 2026-07-15 gate WAV reproduces the
    committed histogram exactly (solo 126 / pair 110 / bucket-3 45) — the
    no-regression proof that the constants resolved identically.
- **Risk notes:** `Config()` (no env) vs `Config.from_env()` matters: replays
  must use pinned defaults, NOT the local `.env`. The retired Mac's `.env`,
  which ran the 2026-07-15 session, set `RTR_HEADCOUNT_MIN_INTERVAL_S=4.0`.
  That is what the replay wants for HC_INTERVAL_S=4.0, but NOT what
  `Config()` defaults to (2.0)! JPad's `.env` sets 2.0, so on JPad neither
  the `.env` nor the defaults reproduce the 07-15 cadence. Resolve
  explicitly: the replay documents *which* config it mirrors and takes an
  override flag; the acceptance replay must reproduce the histogram, which is
  the arbiter. This subtlety is exactly why the item exists.
- **Effort:** S

### M10-06 — Namespace the packages: `readtheroom.*`

- **Problem:** AUDIT naming note. Top-level importable packages are `sensing`,
  `mapping`, `playback`, `dashboard` — extremely generic names in
  site-packages; guaranteed collision risk the day this installs next to
  anything else.
- **Why it matters:** Commercialization only (zero demo value — hence last).
- **Scope:** Move `src/*` under `src/readtheroom/`; update every import,
  `pyproject.toml` entry points and package-find, the three `sys.path` script
  headers, and doc references. Mechanical but total. **Out of scope:**
  renaming modules themselves; any behavior change; doing this before M8/M9
  land (it conflicts with every open branch — schedule when the tree is
  quiet).
- **Acceptance criteria:**
  - Fresh-venv `pip install -e .[dev]` → full suite green; all three console
    scripts (`read-the-room`, `read-the-room-dashboard`,
    `read-the-room-spotify-auth`) run `--help` successfully.
  - `python -c "import sensing"` fails in the fresh venv (the old names are
    gone, not shadow-shimmed).
  - `grep -rn "^from sensing\|^from mapping\|^from playback\|^from dashboard\|import sensing" src/ scripts/ tests/`
    returns nothing.
  - A 10-minute live synth dashboard smoke (models load — the HF cache paths
    and truststore hooks must survive the move).
- **Risk notes:** Do it as ONE commit with no logic changes so review is
  pure-mechanical. `dashboard/static` package-data glob
  (pyproject.toml:63–64) must follow the move or the wheel ships without the
  UI. The egg-info in `src/` regenerates — delete the stale one. Check
  `.claude/` settings and docs for hardcoded module paths.
- **Effort:** L

### M10-07 — Onboarding docs: ARCHITECTURE.md + CONTRIBUTING.md

- **Problem:** The README is excellent but is a *milestone chronicle* — a new
  engineer must reverse-engineer the current-state architecture from seven
  milestones of history. There is no contributor guide (branch/gate
  conventions, evidence-first rules, the single-reference-machine (JPad)
  workflow and how to read the historical Mac evidence, REQUIRES-REVIEW
  areas).
- **Why it matters:** Commercialization: this is the onboarding path; also
  where the M10 gate's cold-start run gets its instructions.
- **Scope:** New `docs/ARCHITECTURE.md`: current-state only — the layer
  diagram (DSP → VAD gate → emotion/headcount workers → RoomState → bridge →
  mapper → controller → provider), the three seams (Consumer,
  PlaybackStateSource, PlaybackProvider) with file pointers, the threading
  model (which thread owns what; the latest-wins pattern; the outside-the-lock
  I/O rule), and the data contracts (RoomState, frames per M10-04, record
  schemas). New `CONTRIBUTING.md`: setup (link README), test/CI expectations,
  the evidence-gated milestone convention, calibration-change rules (measured,
  FIELD-NOTES-logged), and the list of REQUIRES-REVIEW areas from this
  roadmap. **Out of scope:** rewriting the README (add a pointer only);
  API-reference generation.
- **Acceptance criteria:**
  - Every claim in ARCHITECTURE.md carries a `file:symbol` pointer, and a
    reviewer spot-checks 10 at random against the tree (recorded in the PR).
  - The M10 gate's cold-onboarding run uses only README + these two docs; each
    stumble becomes a doc commit — the run log is the evidence.
  - Under 400 lines combined; if it needs more, it is duplicating the code's
    own (excellent) docstrings — link instead.
- **Risk notes:** Write it AFTER M10-04/M10-06 land or it documents a moved
  tree. The failure mode is aspirational architecture docs — describe only
  what `main` does on the day of writing.
- **Effort:** M

### M10-08 — Emotion model license: the shipped model is non-commercial — REQUIRES-REVIEW — **RELEASE BLOCKER**

> **Blocks the first customer release, paid pilots included (founder,
> 2026-12-24).** Private development on the current model continues.

- **Problem:** The emotion layer's default model,
  `audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim`
  (`src/sensing/config.py`, `emotion_model`), is licensed CC BY-NC-SA 4.0, and
  its model card says "for research purpose only". A commercial license exists
  only for a different audEERING model. (Model card and license text read
  2026-12-24.)
- **Why it matters:** Commercialization: RTR can't be sold with this model in
  it. Swapping late costs more, because the V/A bands, the M6 track signatures
  and the super-additivity ratios were all measured through this model.
- **Scope:**
  1. Settle the rights. Lead candidate:
     `3loi/SER-Odyssey-Baseline-WavLM-Multi-Attributes` (MIT; outputs arousal,
     dominance, valence). Open question: it was trained on MSP-Podcast, which UT
     Dallas licenses to companies for a fee (US$10,000 the first year). Whether
     that reaches models trained on the corpus is unknown; get a written answer
     from the model's authors or UT Dallas. Fallbacks: audEERING's commercial
     license (price not checked), or training a model on licensed data.
  2. Compare the candidate with the current model offline, on saved captures:
     inference time on JPad, and how far valence and arousal move per take.
  3. If it goes ahead, a separate change plan covering what must be re-measured.
  **Ruled out:** `tiantiaf/wavlm-large-msp-podcast-emotion-dim`; its project
  README lists commercial use as out of scope. **Out of scope:** the headcount
  model (ECAPA, Apache-2.0) and the VAD (Silero, MIT), whose licenses allow
  commercial use.
- **Acceptance criteria:**
  - The license of the model that ships, and the answer on its training data,
    are recorded in the repo with their sources.
  - The offline comparison's protocol is approved before it runs, and its result
    is recorded in FIELD-NOTES either way. No target numbers.
  - A swap shows the benchmark regression row on JPad.
- **Risk notes:** A swap changes published valence and arousal. It invalidates
  every banked track signature and needs an M6 re-check. There is no valence
  ground truth (M13-03), so the comparison can show speed and shift, not which
  model is right. The candidate has a 24-layer encoder against today's 12, so it
  may be slower. Its card loads it with `trust_remote_code=True`: read and pin
  that code first. It must also run under the current `transformers` pin.
- **Effort:** L

### M10-09 — Music source license: Spotify can't be used in a commercial RTR — REQUIRES-REVIEW — **RELEASE BLOCKER**

> **Blocks the first customer release, paid pilots included (founder,
> 2026-12-24).** Private development on Spotify continues.

- **Problem:** Spotify is the only `PlaybackProvider`. Its Developer Policy says
  not to build products "targeted for use by businesses", that Spotify can't be
  played publicly from a business (bars, restaurants, stores), and that
  commercial uses aren't permitted for apps that stream its music.
  (developer.spotify.com/policy, read 2026-12-24.)
- **Why it matters:** Commercialization: venues are the intended deployment
  (M11), and they are what the policy rules out. Selling RTR to individuals
  is restricted too.
- **Scope:**
  1. Compare music services licensed for business use. Lead candidate:
     Soundtrack, which Spotify's support page points businesses to. It
     reportedly has an API; confirm that in its own documentation.
  2. Check each against what the controller needs from `PlaybackProvider`
     (`src/playback/provider.py`): `devices`, `play`, `queue`, `pause`,
     `now_playing`, `tracks_for`. Also check price, regions, whether its terms
     allow automated selection, and whether it covers public performance.
  3. If one fits, a proposal for a second provider beside Spotify.
  **Out of scope:** building the provider; removing Spotify from development.
- **Acceptance criteria:**
  - A written comparison in `docs/`, each claim with its source and the date it
    was read, and a founder decision on the music source for release.
  - No venue pilot runs on Spotify.
- **Risk notes:** The provider is a clean seam, but the data isn't:
  `data/playlists.json` and the banked track signatures are tied to Spotify
  tracks, so a new source means re-curating and re-learning. A service that
  can't queue or play a chosen track would change the controller's design.
- **Effort:** M for the comparison; the provider is its own item.

**Before release, both items:** a lawyer confirms the reading of these terms, and
the remaining dependencies' licenses are audited. Neither has been done.

---

## M11 — Venue-ready: external microphones and external speakers

**Charter.** Every constant RTR measures was fitted on one capture path at a
time, first the Mac and now JPad's built-in array, with music from the same
laptop's speakers. The intended venue deployment is different (founder
direction, 2026-09-24): **a microphone in the centre of the space, the
dashboard on a background computer, and music from the venue's own
speakers.** The 2026-09-23 and 2026-09-24 XVF3800 sessions (FIELD-NOTES)
showed what happens when the capture path changes and nothing is
re-measured:
- mic gain became a calibration input to the crowd path;
- the PROVISIONAL dominance knots saturated (p50 1.000);
- the arousal correction pinned at its 0.600 clamp, and the pull estimator
  banked nothing;
- sung vocals passed certification and clustered as voices.

M11 proves RTR can be installed in a space it was not calibrated in: the
capture path is known and enforced, the per-install calibration is a written
procedure, and the configurations are compared by pre-registered protocol
rather than by assumption.

**Not started yet, by founder direction.** Development and testing stay on
JPad's built-in mic and speakers until the founder opens this milestone. M11
branches from `main` after M8 (M11-03 touches the engine path), and should
follow M9: the live-performance evidence (M9-03) covers the same vocals and
noise-floor hazards from the live-music side.

**Gate:** a venue-shaped session, on the reference machine, in a space other
than the development room. Conditions:
- a microphone at the centre of the space, music from an external speaker at
  a distance, and at least three people talking;
- the M11-05 per-install calibration pass completed from its runbook by a
  person who did not write it;
- the M11-06 decision rule applied as pre-registered, with the result
  recorded in FIELD-NOTES and the README gate table.

No target numbers: the gate is the protocol run end to end and the decision
recorded with its measurements.

### M11-01 — Enforce the signature `source` stamp — REQUIRES-REVIEW

- **Problem:** v3 signature files carry a capture-path stamp
  (src/sensing/music.py:66), but it is recorded, not enforced. `_load` logs the
  stamp and applies the signatures whatever mic stamped them, and `_save`
  re-stamps the file with the current capture. Any mic change silently blends
  two capture paths' signatures under one label. This was found writing the
  2026-09-24 run sheet (§I), which had to work around it with per-leg files.
- **Why it matters:** With more than one capture path in play, the
  correction applied to published valence/arousal must come from the same
  path that is listening. The 2026-09-24 signatures differed sharply by mic:
  the arousal ref was ~+0.47 on the built-in and ~+0.76 on the array, for the
  same track.
- **Scope:** `TrackSignatureStore` load/save (src/sensing/music.py). On a
  stamp mismatch, do not apply or adapt the loaded signatures, and do not
  overwrite or re-stamp the file. Either keep a per-source file alongside it
  or start empty in memory, and state which in the design note. Unstamped
  v1/v2 files keep today's behaviour unless the reviewer decides otherwise,
  stated explicitly. **Out of scope:** migrating existing files; a signature
  merge across sources; the engine.
- **Acceptance criteria:**
  - Tests: a mismatched stamp means no correction is applied from the file
    and the file's bytes are unchanged after a save cycle; a matching stamp
    loads and applies as today; unstamped files follow the documented rule.
  - Schema changes are additive only; any rename or removal bumps
    `schema_version`, with a `scripts/tuning_report.py` audit (CLAUDE.md
    invariant 9).
- **Risk notes:** This changes which corrections reach published
  valence/arousal: REQUIRES-REVIEW, plan and diff. It must never delete or
  rewrite a signature file, since it is measured evidence. What counts as
  "the same source" (device name, host, capture rate) is part of the review.
- **Effort:** S

### M11-02 — Advisory anchor: never persist a music-inflated floor

- **Problem:** When a track is paused, `playback_active` flips false within
  one 5 s poll. The rolling floor (τ 60 s) still sits at the music's level at
  that moment. `AdvisoryDetector.update` (src/dashboard/bridge.py:74–81) takes
  that floor as the quiet anchor and `_persist_anchor` writes it. Measured
  2026-09-24:
  - leg A: persisted −48.1 dBFS against its quiet anchor of −59.5;
  - leg B: persisted −24.4 against −55.8.

  A dashboard stopped soon after pausing hands the next session (within
  `RTR_PLAYBACK_ADVISORY_ANCHOR_MAX_AGE_S`, 12 h) an anchor ~30 dB too high,
  and the "turn it down" banner cannot fire.
- **Why it matters:** This happens on JPad today, not only in venues. In a
  venue, where parties start with music already on (the reason the anchor
  persists at all, M6), a bad anchor blinds the only playback-loudness
  guardrail for the whole next session. Not venue-specific; it can be pulled
  forward on its own.
- **Scope:** `AdvisoryDetector` anchor seeding and persistence only. For
  example, suppress anchor updates for a settle window after a
  playback→inactive edge, sized from `noise_floor_tau_s` with the provenance
  written at the site. **Out of scope:** the advisory margin, the speech
  epsilon, the engine's floor.
- **Acceptance criteria:**
  - Test: a synthetic frame sequence of quiet (floor −60), then 3 min of
    loud playback (floor chasing up to −25), then a pause, then stop within
    10 s. The persisted anchor stays within 0.5 dB of −60.
  - Test: a genuine quiet change (the floor drops, then holds past the settle
    window with no playback) still updates and persists the anchor.
- **Risk notes:** `envelope_advisory` is a frame-only field set by the bridge
  (bridge.py:170) and is not written to corpus records, so this is not a
  published-semantics change. Re-check that before implementing. Any new
  settle constant follows the tunable pattern: measured default, provenance,
  `RTR_*`, `.env.example`.
- **Effort:** S

### M11-03 — Publish a peak / clip indicator per hop

- **Problem:** Frames publish `loudness_dbfs` (RMS) but no peak level. On
  2026-09-24 the XVF3800 beside the speakers read music at −8.4 dBFS RMS
  with the gain frozen at 2.0, which is plausibly clipping on peaks, and
  nothing on the socket can confirm it. External mics in venues, with unknown
  gain staging next to PA systems, make this the first question of every
  install.
- **Why it matters:** Clipping corrupts every downstream model silently, and
  echo cancellation needs the capture chain in its linear region (XMOS
  tuning guide). The per-install calibration (M11-05) needs this readout to
  set gain.
- **Scope:** `src/sensing/dsp.py` (a peak dBFS and a clipped-sample fraction
  per hop, alongside `rms_dbfs`), one additive `RoomState` field or pair, and
  a dashboard readout. **Out of scope:** any gain control or automatic
  adjustment.
- **Acceptance criteria:**
  - Tests: a synthetic full-scale square wave reports a peak of 0 dBFS and a
    non-zero clip fraction; a −20 dBFS sine reports a peak of about −20 and
    a clip fraction of 0.
  - The benchmark regression row on the reference machine
    (`bench_headcount.py --fallback`) lands within run-to-run variance.
- **Risk notes:** This touches the engine path, so it is blocked behind
  M8-01/M8-02, and the new field lands through M10-04's frame schema if that
  is merged first. It's additive, with no change to existing fields.
- **Effort:** S

### M11-04 — Echo-cancellation routing for a remote array

- **Problem:** The XVF3800's echo canceller only cancels what the host plays
  *through it*. Its reference is the left channel of the USB playback stream
  (XMOS XVF3800 v3.2.1 datasheet; verified 2026-09-24,
  docs/XVF3800-PLAYBACK-RUN-SHEET.md addendum). Venue music on the venue's
  own system gives it no reference. Other limits: a 192 ms tail; a
  reference delay of 0–500 ms, fixed via `AUDIO_MGR_SYS_DELAY`; convergence
  in under 30 s, readable as `AEC_AECCONVERGED`; and a linear-region
  requirement on the speaker chain.
- **Why it matters:** Echo cancellation is the only capability an array has
  that the laptop mic structurally lacks. 2026-09-24 measured the array
  without a reference and it lost every question. Whether it wins *with* a
  reference in a venue-shaped setup is unmeasured.
- **Scope:** A setup procedure plus read-only tooling:
  - the audio routing (Spotify output device = the array; its line out →
    mixer or external speaker);
  - the delay measurement (XMOS `mic_ref_correlate`) and where the result is
    recorded;
  - `scripts/xvf3800_dashboard.py --check` extended to *read*
    `AEC_AECCONVERGED` and report it.

  **Out of scope:** writing any AEC parameter persistently
  (`SAVE_CONFIGURATION` stays forbidden); non-XMOS arrays; changes to
  `audio.py`. RTR already captures the left, AEC-processed channel
  (src/sensing/audio.py:166).
- **Acceptance criteria:** A written procedure that a human follows once on
  the reference machine, with an external speaker at ≥ 2 m. The FIELD-NOTES
  entry records the measured reference delay, the time to
  `AEC_AECCONVERGED` = 1, and the peak level at the mic (M11-03).
- **Risk notes:** Routing the venue's music through a USB accessory makes it
  a single point of failure for the venue's audio. The procedure must say
  what happens if the array is unplugged mid-set. Large rooms' reverb tails
  exceed 192 ms: record residual echo, don't assume it away.
- **Effort:** M

### M11-05 — Per-install calibration pass: inventory, procedure, record

- **Problem:** No list exists of which constants depend on the capture path.
  The evidence so far points to at least these:
  - the dominance knots (`RTR_MUSIC_DOMINANCE_LO/HI`, PROVISIONAL even on
    JPad);
  - the absolute and floor-relative loudness ramps in the crowd path
    (headcount.py:446–453; FIELD-NOTES 2026-09-23 finding 2 and 2026-09-24
    finding 2);
  - mic gain;
  - the advisory margin and speech epsilon (2026-09-24 finding 6: the banner
    went silent on the array because its vocals certified as speech).

  Today these live in one machine's `.env` with provenance in FIELD-NOTES.
- **Why it matters:** Every venue is a new capture path. Without an
  inventory and a procedure, each install is either uncalibrated or a
  bespoke research session.
- **Scope:** A new doc listing every capture-path-dependent constant, its
  current provenance, and the measurement protocol that fits it. A
  per-install record template stating which values were measured where and
  when. A decision, with sign-off, on the mechanism: a plain per-install
  `.env` block within today's precedence (default → `.env` → env var), or a
  new profile layer. The recommendation is `.env` unless the inventory shows
  it can't hold. **Out of scope:** refitting any constant (each refit is its
  own calibration event); automatic self-calibration.
- **Acceptance criteria:**
  - The inventory cites a code site and a FIELD-NOTES provenance line for
    every entry.
  - The procedure is run once on JPad's built-in path and once on a second
    capture path, with both records filed.
  - A reviewer confirms that the two records can be compared field by
    field.
- **Risk notes:** This is where "per-machine calibration is not doctrine
  until measured twice" (CLAUDE.md) becomes per-install. The procedure must
  carry that rule rather than bless one-shot fits. Promoting any value to a
  `config.py` default is out of scope here.
- **Effort:** M

### M11-06 — Venue-configuration comparison protocol — REQUIRES-REVIEW

- **Problem:** The 2026-09-24 verdict covers only the co-located case (mic
  beside the speakers). The venue configurations are unmeasured.
- **Why it matters:** The venue default must come from a pre-registered
  comparison, like the 09-24 §G rule, not from the co-located result or from
  the array's spec sheet.
- **Scope:** A run sheet in the house pattern
  (docs/XVF3800-PLAYBACK-RUN-SHEET.md is the template). Configurations,
  each with its own per-leg isolation directory:
  - **(i)** the JPad built-in, co-located: the baseline, a repeat of 09-24
    leg B;
  - **(ii)** a remote mic at the centre, music from an external speaker at a
    distance, with no AEC reference;
  - **(iii)** the same as (ii), with the music routed through the array's
    line out (M11-04).

  Legs: talking marks measured from each mic, drift legs as in 09-24 (ABA at
  minimum, ABBA preferred), at ≥ 2 music levels (09-24 finding 5), and both
  solo and ≥ 3-person talking legs (09-24 caveat: neither mic has seen a
  group under playback). Measures: run sheet §F, plus the peak level (M11-03)
  and `AEC_AECCONVERGED`. **Out of scope:** any in-session tuning.
- **Acceptance criteria:**
  - The decision rule is written and signed off **before** the session.
  - The FIELD-NOTES entry reports per-leg, per-phase tables with the drift
    shown, and the rule worked measure by measure.
  - A written venue-default decision, with the configurations it does and
    doesn't cover.
- **Risk notes:** This is a live session with people in the room, so it is
  human-run on the reference machine (REQUIRES-REVIEW): Claude writes the
  protocol and a human executes it. Record consent from everyone present.
  Default any new capture to off.
- **Effort:** M (mostly human time)

---

## Deferred / rejected — the no-silent-drops ledger

Every AUDIT item not in the backlog above, with its disposition:

- **Finding 8a — engine-thread disk I/O** (signature saves music.py:238,
  advisory anchor bridge.py:110): **ACCEPTED AS-IS.** Both writes are
  throttled (10 s / 0.5 dB), the M2–M7 gate rows show the heartbeat inside
  budget with them present, and M9-05's soak protocol becomes the standing
  monitor (tick-gap count would expose a stall). Revisit only if a soak run
  shows tick gaps correlated with save timestamps.
- **Finding 8b — post-stall VAD flood** (vad.py:44 after a >12 s stall):
  **DEFERRED.** Self-correcting, occurs only after a stall that is itself the
  real bug, and capped by the 12 s ring. M9-05's tick-gap metric will show
  whether it happens in practice; file a bounded-drain item only with a
  measured occurrence.
- **Finding 8f — `_handle` loses a recommendation when bootstrap `play()`
  raises** (controller.py:263–289): **DEFERRED.** The degrade-to-shadow
  semantics are deliberate; a retry loop risks replaying a stale rec after
  recovery, which is worse than holding. Revisit only if the M9 dress
  rehearsal or a live session logs this path actually firing.
- **AUDIT note — `RoomState` shallow-frozen (mutable dicts inside a frozen
  dataclass)**: **REJECTED.** No consumer mutates frames today, all consumers
  are in-repo, and deep-freezing costs allocations on the heartbeat for a
  purely theoretical hazard. M10-04's schema test is the guard that matters.
- **AUDIT note — `wait_for_code` stray-request race in the OAuth callback
  server** (spotify_auth.py:62–106): **REJECTED.** One-shot interactive flow,
  human present, worst case is "run it again"; hardening it buys nothing for
  either goal.
- **Finding 3 — `separation_score` returns 0.0 when every cluster is a
  singleton** (headcount.py `separation_score`; was M8-05):
  **SHELVED (founder, 2026-10-09).** Measured before any code change,
  `HeadcountEstimator` defaults, n mutually distant 192-d embeddings of
  1.25 s each, speech ratio 0.9, −25 dBFS. Every singleton falls below the
  min-mass floor, so `raw_clusters` 1 and fragmentation 1.00, and `smear`
  is 1: the "babble confetti" crowd signature, not a masked corner. For
  every n from 3 to 40, today: crowd weight 0.686, log2 5.51 (crowd
  regime). As specced (None): crowd weight 0.000, log2 0.00 (solo),
  confidence 0.10–0.40. The 0.0 is semantically "undefined read as
  collapsed", but here collapsed is the right answer, and the fix would
  invert loud fragmented crowds to solo. Quiet input is unaffected either
  way. Pinned by `test_all_singleton_confetti_reads_as_crowd_SHELVED_M8_05`
  in `tests/test_headcount.py`. Revisit only with a design that keeps this
  case in the crowd regime (for example, None only when the singletons are
  mass-passing), as its own REQUIRES-REVIEW plan, re-gated on the
  2026-07-15 gate-WAV replay.
- **AUDIT note — torch/numpy/speechbrain version pins**: **ACCEPTED AS-IS,
  explicitly out of scope everywhere above.** The pins were set for the Intel
  Mac's wheels and are documented at the pin site (pyproject.toml:10–28). The
  Mac was retired on 2026-09-30, so their original reason is gone, but they
  stay until lifting them is decided deliberately. Any change is its own
  evidence-gated event on JPad (a benchmark regression row plus the
  2026-07-15 gate-WAV replay), not roadmap hygiene.
