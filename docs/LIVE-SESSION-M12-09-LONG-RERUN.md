# Live session — M12-09 long run, re-run on the M12-10 step 2 build — run sheet (approved by the founder, 2026-12-19)

**Why.** The first long run (2026-12-18, `docs/LIVE-SESSION-M12-09-LONG.md`)
was read **inconclusive** by the founder (2026-12-19): coverage 268 of 270
music reports, and the run wasn't executed as specified (Spotify on the
Amazon device at launch, a relaunch that left the first dashboard running,
mic input at 44 %, a stop at 23:49 that was noted as 23:59). It still
recorded the canceller **11–30 dB louder than the mic for 22 minutes**
after RTR's own pick of a quiet Mozart Adagio, with no slip, ended only by a
dropout burst (FIELD-NOTES 2026-12-18). M12-10 step 2 (the long-term
power floor, `103a0ff`, κ 0.1 / τ 10 s) was built for exactly that
mechanism and measured offline (FIELD-NOTES 2026-12-19). It has never run
live.

This re-run asks the first sheet's question again, on the step 2 build:
**with cancellation on, during ordinary use, does the canceller ever stay
wrong for 60 s or more?** It is also the live check of step 2 that its
offline replays couldn't give (the 12-18 failure had no clip), and the
evidence `docs/M12-10-PLAN.md` D3 asked for before step 2 merges.

## What changed from the first sheet

| | first sheet (2026-12-18) | this re-run |
|---|---|---|
| code | `main` @ `2f7ef2a` (no floor) | **`m12-10-step2-floor` @ `103a0ff`** (floor κ 0.1, τ 10 s). If step 2 has merged by then, `main` at the merge commit |
| measures, thresholds, readings | 0.5 dB, 6 reports, 180 s; coverage 270 music reports + 5 slip episodes | **unchanged** (pre-registered; comparable with 12-18) |
| Spotify device | "playing on the laptop" | **checked twice**: by the founder before launch, and by Claude from the dashboard's frames after launch (section E) |
| mic input | 34 % (noted) | **34 %, set and checked before launch**; 12-18 ran at 44 % |
| the relaunch | `Ctrl+C`, then launch B | **`Ctrl+C` only (closing the window doesn't stop it), and Claude confirms nothing is left on :8000 before launch B** (section F) |
| the stop | founder notes the time | **Claude reads the stop time from the log** and reports coverage before the founder stops (section H) |
| picks | Hip-Hop ~10 min, "any other genre" ~20, Hip-Hop ~40 | Hip-Hop ~10; **a quiet genre ~20 (Classical or Jazz, low)**, a deliberate loud → quiet change (decision A3); Hip-Hop ~40 |
| length | ≥ 60 min from launch A | ≥ 60 min **and** coverage met (section H) |

## The measure (unchanged from the first sheet)

Each `canceller:` line (every 10 s) carries lock state, lag, re-locks, the
energy reduction E(mic) / E(clean) over those 10 s, and the reference level.

- **Music report:** a report whose reference is not `silent`.
- **Bad report:** a music report that is `not locked`, or whose reduction
  is **≤ 0.5 dB**.
- **Unrecovered run:** **6 or more consecutive bad reports (≥ 60 s)**,
  outside a first-lock window.
- **First-lock window:** after each launch, from the first music report to
  the first `locked` report. A first lock taking **more than 180 s** counts
  as an unrecovered run.
- **Slip episode:** a report with a new re-lock (`relocks=+N`), or a lag
  change between consecutive reports. Episodes closer than 30 s are merged.
  `lost=` is not used to count slips.

The definitions' provenance is in the first sheet. They are not changed
here.

## A. Decisions (founder, 2026-12-19: all five approved as recommended)

1. **This sheet, with the measure and the reading (section G) unchanged
   from the first sheet: approved.** Changing a threshold now would
   break the comparison with 12-18 and 12-10.
2. **Run on the step 2 branch before it merges: approved.** The
   plan's D3 has the step 2 diff merge after the long run; this run is that
   evidence. Running on `main` (no floor) would repeat 12-18.
3. **The ~20 min pick is a deliberate loud → quiet change (Classical or
   Jazz, low, after Hip-Hop): approved.** It's the M12-10 trigger,
   which RTR produced by itself on 12-18; asking for it makes sure the run
   tests the floor at least once. (Note it in the events; RTR may also pick
   quiet tracks on its own.)
4. **No audio is recorded** (`RTR_DEBUG_CANCEL_CLIP_S=0`): approved. The log and the
   frames are kept under `data/` (CLAUDE.md, recording policy). Same as the
   first sheet.
5. **Length: at least 60 minutes from the first launch, and not before
   Claude reports coverage met** (section H): approved. Longer is better.

## B. Preflight — Claude, before the dashboard starts

1. The checkout is on `m12-10-step2-floor` at `103a0ff` (or the step 2
   merge on `main`), with a clean tree. `src/sensing/aec.py` has
   `LONG_POWER_FLOOR = 0.1` and `LONG_POWER_TAU_S = 10.0`.
   `python -m pytest -q` passes.
2. No dashboard or recorder process is running, and nothing listens on
   :8000 (FIELD-NOTES 2026-09-06).
3. `.env` has no `RTR_PLAYBACK_REFERENCE_*`, `RTR_PLAYBACK_CANCEL_*` or
   `RTR_DEBUG_*` lines, `RTR_HEADCOUNT_RESCUE_ENABLED` is unset or 0, and
   `RTR_PLAYBACK_DEVICE_NAME` names the laptop (`JPAD`).
4. `.venv\Scripts\python.exe -c "import dashboard.__main__"` works, and
   `scripts/record_frames.py --help` runs.
5. The log and frame names below are **not already taken** in
   `data/sessions/`. A redirect overwrites.
6. Claude fills in `<DATE>` below, and gives the founder the filled-in
   commands in the Claude Code chat on the laptop, ready to copy and paste
   into the PowerShell windows (founder, 2026-12-19: easier than a phone).
   The founder runs them at the laptop, so the 1.5 m reading distance
   (FIELD-NOTES 2026-11-23) doesn't apply to them.

## C. Conditions (founder; note them, don't force them)

Copy into the FIELD-NOTES entry, filled in.

| setting | value |
|---|---|
| Room / spot | the living-room alcove, laptop on the TV stand in the usual spot (note if elsewhere) |
| People | count **and initials**, and every change with its time. 4–6 is the comparable range |
| Seating | rough distances from the laptop |
| Windows volume | 32 % for up to 5 people, 66 % for about 8. Note every change with its time |
| **Mic input** | **34 %: set it before launch** (Settings → System → Sound → the microphone → Input volume). 12-18 was found at 44 % |
| Dolby Atmos | on |
| Spotify | 100 %, Normalize on, EQ flat, **playing on this computer**: open the device picker (speaker icon, bottom right) and choose this computer, **not the Amazon device** |
| Do Not Disturb | on |
| Other sound | note any TV, console or second speaker playing |
| Other apps, power | note what's open and whether it's plugged in (12-18: plugged in, Chrome open) |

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

**First, start Spotify on this computer** (section C) and let a song play.
Then launch with the music already running.

**Window 1, the dashboard, launch A** (a fresh window):

```powershell
cd C:\dev\read-the-room
$env:RTR_PLAYBACK_REFERENCE_ENABLED = "1"
$env:RTR_PLAYBACK_CANCEL_ENABLED = "1"
$env:RTR_DEBUG_CANCEL_CLIP_S = "0"
cmd /c ".venv\Scripts\python.exe -m dashboard > data\sessions\live-<DATE>-m12-09-rerun-a.log 2>&1"
```

Open http://127.0.0.1:8000. **Tell Claude it's up.** Claude confirms, from
the process list and the log:
- the process on :8000 is the one just started (creation time, command
  line);
- the log shows `playback reference from 'Speakers …'` and `analysing
  '… (playback cancelled)'`;
- **the reference is not `silent`** in the first canceller reports, and the
  frames' `now_playing.device_id` is the laptop's, not `…_amzn_…`. If it
  is the Amazon device, the founder switches Spotify to this computer
  before anything else, and notes the time.

**Window 2, the frame recorder** (once Claude has confirmed):

```powershell
cd C:\dev\read-the-room
.venv\Scripts\python.exe scripts\record_frames.py --out data\sessions\live-<DATE>-m12-09-rerun.frames.jsonl
```

Claude confirms the frames file is growing.

## F. Events (founder; note each time to the minute or better)

Otherwise, use it normally: talk, play games, let RTR pick the songs.

| when (from launch A) | event | why |
|---|---|---|
| ~10 min | genre pick, **Hip-Hop / mid** | as in the first sheet |
| ~20 min | genre pick, **Classical or Jazz / low** (decision A3) | the loud → quiet change step 2 is meant to survive |
| **~30 min** | **relaunch, music still playing** (below) | a first lock under load |
| ~40 min | genre pick, **Hip-Hop / mid** | a pick after the relaunch; quiet → loud |
| 60 min or later, **after Claude reports coverage met** | stop (section H) | |

**The relaunch, step by step:**
1. In window 2 (recorder) press `Ctrl+C`; then in window 1 (dashboard)
   press `Ctrl+C` and answer `Y`. **Don't close the windows instead**: on
   12-18 that left the dashboard running and launch B failed to bind.
2. **Tell Claude.** Claude checks that no dashboard or recorder process is
   left and nothing listens on :8000. If something is, Claude says which
   process, and stops it only with the founder's OK.
3. Launch B in window 1 (the variables are still set; if it's a new
   window, set all three first). The log name is new:

   ```powershell
   cmd /c ".venv\Scripts\python.exe -m dashboard > data\sessions\live-<DATE>-m12-09-rerun-b.log 2>&1"
   ```

4. Tell Claude it's up; Claude confirms as in E. Then restart window 2 with
   **the same command** (it appends).

If launch B ever fails (e.g. a bind error), **don't reuse its log name**:
the next attempt is `-b2`, as on 12-18.

- **Don't pause or skip in Spotify** (ROADMAP M9-08). Change songs only
  with dashboard picks.
- **Write down:** launch times, each pick, the relaunch, volume changes,
  who's there and every change, anything odd (notifications, a game or TV
  with sound, someone right by the laptop, music that seems to stop).
- **No mid-session tuning.** If something looks wrong, note the time and
  carry on.

## G. Pre-registered reading (unchanged from the first sheet)

**Data.** Every `canceller:` line in the launch logs, with the definitions
above. The frames and the event notes are context.

**Coverage.** Conclusive only with **≥ 270 music reports (45 min)**
outside first-lock windows, across both launches, and **≥ 5 slip
episodes**. Otherwise inconclusive: run longer next time.

**Readings** (one of L1 / L2, or inconclusive):
- **L1, recovery holds:** coverage met, **no unrecovered run**, and every
  first lock ≤ 180 s. On this build, together with 12-10's same-clip
  comparison (the D3 re-check criterion in
  `docs/M12-CANCEL-DEFAULT-PLAN.md`, on the parked `cancel-on-by-default`
  branch, `4a1903b`), it is the evidence for the founder's
  decisions on merging step 2 and on `cancel-on-by-default`. It is not
  those decisions.
- **L2, the canceller stays wrong:** at least one unrecovered run (or a
  first lock over 180 s). Report each one: start, length, what preceded
  it (the event notes, the nearest song change, any dropout burst, the lag
  and re-lock history), its reduction (negative = louder than the mic, the
  12-18 failure; ~0 = doing nothing), and its frames. Next: back to M12-10
  (F2) or M12-09 on that evidence; `cancel-on-by-default` stays parked.
- **Inconclusive:** coverage not met; cancellation fell back to raw
  (`playback cancellation off (…)` in a log); a crash; most of the run with
  nothing playing; or the build checked in B wasn't the one running.

**Reported, not decided on:**
- everything the first sheet reported (slip episodes and recovery times,
  dropout rate and bursts, `lost=` against lag changes, song-change
  transients, frames per 10 minutes, headcount against the known N);
- **against 12-18, same definitions:** the bad-report share (88 % / 45 %
  there), the longest bad run, reports ≤ −10 dB (116 / 2), and how the
  canceller behaved after each loud → quiet change (the A3 pick and any
  quiet track RTR picks by itself);
- the *Dangerous*-type case (quiet → loud swell, step 2's known cost,
  FIELD-NOTES 2026-12-19): any report that goes negative within ~30 s after
  the music gets much louder.

## H. Stop and afterwards

**Before stopping:** after 60 minutes, ask Claude for coverage. Claude
counts the music reports outside first-lock windows so far, across both
logs, and says whether 270 is met. If not, keep going.

**Stop.** `Ctrl+C` in window 2, then in window 1, and answer `Y`. Tell
Claude it's done, with the notes from F. **Don't paste the logs.** Claude
confirms nothing is left running and reads the stop time from the logs'
last lines (12-18's noted 23:59 was 23:49 in the files).

**Analysis (Claude):**
1. Parse every launch log's `canceller:` lines; mark music reports, bad
   reports, first-lock windows, slip episodes and unrecovered runs.
2. Check coverage, then section G line by line.
3. The 12-18 comparison and the frames measures.
4. The FIELD-NOTES entry (conditions, events, measures, the reading) and
   the ROADMAP M12-09 and M12-10 notes.
5. The logs and frames are kept under `data/` and never committed.
6. Then the founder's decisions, on whichever reading holds.

## I. Hard don'ts

- **Claude never starts** the dashboard, the frame recorder or a capture,
  and never stops one without the founder's OK.
- **No diagnostic clip** in this run (`RTR_DEBUG_CANCEL_CLIP_S=0`).
- **Never reuse a log name.**
- **Nobody is logged without being told** first.
- **No mid-session tuning. Never enable the headcount rescue.**
- **Don't pause or skip in Spotify** (M9-08).
- **Don't close a dashboard window to stop it:** `Ctrl+C`.

## J. Optional, after the stop — a first live look at M13-01 and M13-04

Added 2026-12-24 (founder). About 10 minutes, and not part of this sheet's
question: the build above has neither the headcount label (M13-01) nor the new
energy score (M13-04), so the re-run can't check them. The label shows mostly with
several people in the room. No audio is saved here either.

After section H's stop, once the logs are safe and Claude has confirmed nothing is
left running:

1. With the founder's OK, Claude switches the checkout to the M13 build, checks
   the tree is clean, and runs the test suite.
2. The founder launches, in a fresh window, with Spotify already playing on this
   computer:

   ```powershell
   cd C:\dev\read-the-room
   $env:RTR_PLAYBACK_REFERENCE_ENABLED = "1"
   $env:RTR_PLAYBACK_CANCEL_ENABLED = "1"
   $env:RTR_DEBUG_CANCEL_CLIP_S = "0"
   cmd /c ".venv\Scripts\python.exe -m dashboard > data\sessions\live-<DATE>-m13-look.log 2>&1"
   ```

   and in a second window:

   ```powershell
   cd C:\dev\read-the-room
   .venv\Scripts\python.exe scripts\record_frames.py --out data\sessions\live-<DATE>-m13-look.frames.jsonl
   ```

3. Talk normally for 10 minutes. Glance at the headcount card now and then: does
   it ever say **"count unclear"**, and when?
4. `Ctrl+C` in the second window, then the first.

**What Claude checks:** `headcount_basis` is on every frame that has a headcount
and never before the first; the card's wording matches it; `energy` equals the
new three-part score to rounding; nothing crashed. This is a look, not a gate, and
no reading of it changes a value. This build doesn't have the M12-10 step 2 fix,
so ignore how well the music is removed.
