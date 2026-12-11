# Live session — M12-09 long run: does a slip ever fail to recover? — run sheet

**Why.** On 2026-12-10 the live canceller matched offline `cancel()`
window for window under four people's conversation (18.2 dB music
reduction both ways). Every reference slip recovered within ~10–30 s,
including a burst of 12 dropout warnings that moved the lag ~210 ms
(FIELD-NOTES 2026-12-10, reading R4 + R3, and its addendum). On
2026-11-21, by contrast, a third of the frames had clean louder than raw
for minutes at a time. The addendum ruled out the code, song changes and
the dropout rate as the difference. What's left is **recovery**: something
on 11-21 kept the canceller wrong far longer than anything seen since.
A 20-minute session can miss a rare failure. This run is long and ordinary,
and it repeats 11-21's known differences (music already playing at launch,
a relaunch while music plays, several genre picks). The 10 s canceller log
lines then answer the question directly (ROADMAP M12-09, 2026-12-10
notes).

**Branch:** `main`. No code change: the diagnostics merged in `d3044d1`
already log the canceller every 10 s.
**Founder-run**, with whoever is around: ideally **4–6 people** (11-21 had
5, 12-10 had 4), talking, playing games, ordinary use. The founder alone
is acceptable but less comparable. **No audio is saved**: the diagnostic
clip is off. Claude never starts the dashboard or the frame recorder.
At least 60 minutes, plus Claude's preflight and analysis.

**What it answers.**
1. With cancellation on, during ordinary use, does any slip leave the
   canceller unlocked or ineffective for 60 s or more?
2. After each launch with music already playing, how long until first
   lock?
3. What precedes any failure: a relaunch, a genre pick or song change, a
   dropout burst, or nothing visible?

## The measure (from the log)

Each `canceller:` line (every 10 s) carries lock state, lag, re-locks,
the energy reduction E(mic) / E(clean) over those 10 s, and the reference
level (`silent` when nothing plays). Since the M12-09 clip fix
(`14b52d6`) the level is read behind the loopback's head, so it is
reliable.

- **Music report:** a report whose reference is not `silent`.
- **Bad report:** a music report that is `not locked`, or whose reduction
  is **≤ 0.5 dB**. 0.5 dB is the top of 11-21's frame medians (0.1 and
  0.5 dB, FIELD-NOTES 2026-11-21): a canceller doing as little as it did
  that night. Talk alone does not produce long runs of these: on
  2026-12-10, 9 of ~109 locked music reports were ≤ 0.5 dB, scattered.
- **Unrecovered run:** **6 or more consecutive bad reports (≥ 60 s)**,
  outside a first-lock window. On 2026-12-10 the longest run in two
  cancellation-on logs (169 reports) was **3** (30 s, the 22:59 burst).
  60 s is twice that.
- **First-lock window:** after each launch, from the first music report to
  the first `locked` report. Measured 2026-12-10: **110 s** (music already
  playing, people talking) and **40 s** (the 23:28 relaunch). A first lock
  taking **more than 180 s** counts as an unrecovered run.
- **Slip episode:** a report with a new re-lock (`relocks=+N`), or a lag
  change between consecutive reports. Episodes closer than 30 s are merged.
  `lost=` is **not** used to count slips: it read negative through the
  12-10 burst (FIELD-NOTES 2026-12-10 addendum).

## A. Decisions (founder, 2026-12-11)

1. **This sheet and the reading in section G: approved,** including the
   thresholds above (0.5 dB, 6 reports, 180 s) and the coverage rule
   (270 music reports, 5 slip episodes). They're pre-registered: they
   can't change afterwards.
2. **No audio is recorded: approved** (`RTR_DEBUG_CANCEL_CLIP_S=0`). The log and the
   frames are room-derived logs, kept under `data/` (CLAUDE.md, recording
   policy). Everyone present is told before the dashboard starts
   (section D).
3. **The frame recorder: approved** (`scripts/record_frames.py`), for the
   11-21 comparison measures and headcount.
4. **Length: at least 60 minutes: approved,** from the first launch. Longer is better;
   stop whenever the evening ends.

## B. Preflight — Claude, before the dashboard starts

1. The main checkout is on `main`, with a clean tree. `python -m pytest -q`
   passes. `src/sensing/audio.py` has `DIAG_REF_DELAY_S`.
2. No dashboard process is running, and nothing listens on :8000
   (FIELD-NOTES 2026-09-06).
3. `.env` has no `RTR_PLAYBACK_REFERENCE_*`, `RTR_PLAYBACK_CANCEL_*` or
   `RTR_DEBUG_*` lines. `RTR_HEADCOUNT_RESCUE_ENABLED` is unset or 0.
4. `.venv\Scripts\python.exe -c "import dashboard.__main__"` works (the
   `.exe` launchers are blocked by Device Guard since 2026-12-10).
   `scripts/record_frames.py --help` runs.
5. The log and frame names below are **not already taken** in
   `data/sessions/`. A redirect overwrites; on 2026-12-10 a reused command
   overwrote the session log.
6. Claude fills in `<DATE>` below.

## C. Conditions (founder; note them, don't force them)

Copy into the FIELD-NOTES entry, filled in.

| setting | value |
|---|---|
| Room / spot | the living-room alcove, laptop on the TV stand in the usual spot (note if elsewhere) |
| People | count and initials, and **every change with its time**. 4–6 is the comparable range; more is fine, but note it |
| Seating | rough distances from the laptop |
| Windows volume | 32 % for up to 5 people, 66 % for about 8 (the operating conditions). Note every change with its time |
| Mic input | 34 % (check it) |
| Dolby Atmos | on |
| Spotify | 100 %, Normalize on, EQ flat, **playing on the laptop**, not another device |
| Do Not Disturb | on: the reference records every sound the laptop plays |
| Other sound | note any TV, console or second speaker playing; it isn't in the reference |
| Other apps, power | note what's open and whether it's plugged in (both were suspects on 11-21) |

## D. What to tell people (before starting)

> "I'm building a system that listens to a room and picks music for it.
> For the next hour or so my laptop will play music and log numbers about
> the room: how loud it is, how much of its own music it removed, how many
> voices it thinks there are. No audio is saved, and nothing is
> transcribed or shared. I keep the numbers while I'm building. Is
> everyone OK with that?"

Everyone present must agree. Anyone who arrives later is told, and the
time noted. If anyone objects, don't run.

## E. Start (founder; separate PowerShell windows, not Claude's `!`)

**First, start Spotify on the laptop** and let a song play, as on 11-21
and 12-10. Then launch with the music already running.

**Window 1, the dashboard, launch A** (a fresh window):

```powershell
cd C:\dev\read-the-room
$env:RTR_PLAYBACK_REFERENCE_ENABLED = "1"
$env:RTR_PLAYBACK_CANCEL_ENABLED = "1"
$env:RTR_DEBUG_CANCEL_CLIP_S = "0"
cmd /c ".venv\Scripts\python.exe -m dashboard > data\sessions\live-<DATE>-m12-09-long-a.log 2>&1"
```

Open http://127.0.0.1:8000. **Tell Claude it's up** so Claude can confirm
the serving process.

**Window 2, the frame recorder** (once Claude has confirmed):

```powershell
cd C:\dev\read-the-room
.venv\Scripts\python.exe scripts\record_frames.py --out data\sessions\live-<DATE>-m12-09-long.frames.jsonl
```

## F. Events (founder; note each time to the minute or better)

Otherwise, use it normally: talk, play games, let RTR pick the songs.

| when (from launch A) | event | why |
|---|---|---|
| ~10 min | genre pick on the dashboard ("play it"), **Hip-Hop / mid** | 11-21 made four picks; picks and song changes are where clean-louder runs appear |
| ~20 min | genre pick, any other genre | as above |
| **~30 min** | **relaunch, music still playing**: `Ctrl+C` in window 1 (answer `Y`). Window 2 stops by itself ("dashboard closed the connection"). Then launch B in window 1 (below) and restart window 2 with **the same command** (it appends) | 11-21 relaunched with music playing; a first lock under load is the one condition never measured cleanly |
| ~40 min | genre pick, Hip-Hop / mid again | a pick after the relaunch |
| 60 min or later | stop (section H) | |

**Launch B** (same window 1; the variables are still set, and the log name
is new):

```powershell
cmd /c ".venv\Scripts\python.exe -m dashboard > data\sessions\live-<DATE>-m12-09-long-b.log 2>&1"
```

- **Don't pause or skip in Spotify** (ROADMAP M9-08: a human pause
  doesn't hold while people talk). Change songs only with dashboard picks.
- **Write down:** launch times, each pick, the relaunch, volume changes,
  who's there and every change, and anything odd: notifications, a game
  or TV with sound, someone sitting right by the laptop, apps opening.
- **No mid-session tuning.** If something looks wrong, note the time and
  carry on.

## G. Pre-registered reading (written before the run)

**Data.** Every `canceller:` line in the two logs, with the definitions
in "The measure". The frames and the founder's event notes are context.

**Coverage.** Conclusive only with **≥ 270 music reports (45 min)**
outside first-lock windows, **across both launches**, and **≥ 5 slip
episodes**. Otherwise the run didn't test recovery: inconclusive, and run
longer next time.

**Readings** (one of L1 / L2, or inconclusive):
- **L1, recovery holds:** coverage met, **no unrecovered run**, and every
  first lock ≤ 180 s. Together with 12-10's same-clip comparison (live
  within run-to-run variance of offline, the D3 re-check criterion in
  `docs/M12-CANCEL-DEFAULT-PLAN.md`), this is the evidence base for the
  founder's decision on `cancel-on-by-default`. It is not the decision
  itself.
- **L2, a slip fails to recover:** at least one unrecovered run (or a
  first lock over 180 s). Report each one: start, length, what preceded it
  (the event notes, the nearest song change, any dropout burst, the lag
  and re-lock history), and its frames. Next: a fix proposal aimed at
  recovery, on that evidence. If the cause can't be read from the log, a
  clip session that reproduces the preceding event comes first.
  `cancel-on-by-default` stays parked.
- **Inconclusive:** coverage not met; cancellation fell back to raw
  (`playback cancellation off (…); analysing the raw mic` in a log); a crash;
  or most of the run with nothing playing.

**Reported, not decided on:**
- slip episodes by type (reset, shift, lag change) and recovery time each,
  i.e. bad reports from the episode's start until the first good one;
- dropout warnings per minute, and bursts (≥ 5 within 30 s);
- `lost=` against the lag changes (the 12-10 discrepancy);
- song-change transients: bad reports, and clean-louder frames, within
  20 s after a song change;
- frames per 10 minutes: raw − clean median and clean-louder share (the
  11-21 measures);
- headcount buckets against the known N (M12-07 evidence: on 12-10, 4
  people read `solo` with the music 18 dB down).

## H. Stop and afterwards

**Stop.** `Ctrl+C` in window 2, then in window 1, and answer `Y`. Tell
Claude it's done, with the notes from F. **Don't paste the logs.**

**Analysis (Claude):**
1. Parse both logs' `canceller:` lines; mark music reports, bad reports,
   first-lock windows, slip episodes and unrecovered runs.
2. Check coverage, then section G line by line.
3. Frames: per-10-minute measures, song-change transients, headcount.
4. The FIELD-NOTES entry (conditions, events, measures, the reading) and
   the ROADMAP M12-09 note.
5. The logs and frames are kept under `data/` and never committed.
6. Then the founder's decision, on whichever reading holds.

## I. Hard don'ts

- **Claude never starts** the dashboard, the frame recorder or a capture.
- **No diagnostic clip** in this run (`RTR_DEBUG_CANCEL_CLIP_S=0`).
- **Never reuse a log name**: launch B has its own.
- **Nobody is logged without being told** first.
- **No mid-session tuning. Never enable the headcount rescue.**
- **Don't pause or skip in Spotify** (M9-08).
