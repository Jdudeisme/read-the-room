# Live session — M13-02 stage 2, before the M12-09 re-run — run sheet

**Status:** draft, 2026-12-24, awaiting the founder's approval (section A).
Human-run on JPad by the founder. Claude never starts or stops a capture.

**Why.** Stage 1 (FIELD-NOTES 2026-12-24) separated the founder alone from one
group of four, and fixed the cut at **0.8913**. It had one solo voice and no
pairs. This records other voices, alone and in pairs. The rule is in
`docs/M13-02-PLAN.md` and its scoring is in `scripts/m13_alone_or_not.py`, both
committed before any of these takes exist.

**The evening, in order:**

| part | what | about | audio saved? |
|---|---|---|---|
| 1 | these takes, two guests | 1 hour | **yes** |
| 2 | the M12-09 re-run, by its own sheet (`docs/LIVE-SESSION-M12-09-LONG-RERUN.md`) | 60–90 min | no |
| 3 | optional: a first live look at M13-01 and M13-04 | 10 min | no |

RTR is **off** during part 1. A second stream on this mic changed voice distances
on 2026-09-06.

## A. Decisions (founder)

1. **Two guests before the re-run; the other two another evening.**
   **Recommended.** Four guests in one go is two hours of takes before a session
   that needs people fresh. The rule gives no verdict until four guests are in,
   so nothing is read early.
2. **Part 3 at the end, on the M13 build.** **Recommended.** The re-run is pinned
   to the M12-10 step 2 build, which has neither the headcount label nor the new
   energy score, so it can't check them. The label shows mostly with several
   people in the room, which is that evening.
3. **This sheet.**

## B. Preflight — Claude, before anyone arrives

1. The checkout is the re-run's (its section B). The capture script is the same
   on both builds, so nothing is switched between parts 1 and 2.
2. `.venv\Scripts\python.exe scripts\capture_room_wav.py --list-devices` names
   `Microphone Array on SoundWire D`.
3. No dashboard or recorder is running, and nothing listens on :8000.
4. No `data/captures/m13s-<DATE>-*` file exists.
5. Claude puts every command below in the Claude Code chat on the laptop, with
   `<DATE>` filled in, each in its own block, ready to paste into PowerShell.

## C. Conditions — set before the first take, then leave alone

| setting | value |
|---|---|
| Mic input volume | **34 %** (12-18 was found at 44 %) |
| Dolby Atmos | on |
| Do Not Disturb | **on**: the takes also record everything the laptop plays |
| Power | plugged in, lid open; the laptop must not sleep |
| Where people sit | the talker about 0.6 m in front of the laptop; a pair side by side, both within 1 m |
| Room, other sound | note the room; TV, console and second speakers off |
| Windows volume, music takes | **66 %** |
| Spotify, music takes | 100 %, **playing on this computer**, repeat-one on, track H: "Surround Sound", `spotify:track:1udwFobQ1JoOdWPQrp2b6u` |

## D. What to tell the guests — part 1

> "Before the music part, I'd like to record you talking for a few minutes at a
> time, alone and with each other, to teach my system to tell one person from
> two. **This part saves the audio.** It stays on this laptop and I keep it while
> I'm building. It isn't transcribed or shared, and I label it by number, not
> name. You can stop at any time and I'll delete your takes. Is that OK?"

Everyone who will be heard must agree. If anyone doesn't, skip part 1. If someone
asks later for their takes to be deleted, they are.

Guests are **V1** and **V2** in every name and note; the founder is **F**. The
second evening uses V3 and V4. Who is who is not written down in the project.

## E. The takes

Paste this once, in a fresh PowerShell window:

```powershell
cd C:\dev\read-the-room
function Start-Take($Id, $Note) {
  $n = "m13s-<DATE>-$Id"
  if (Test-Path "data\captures\$n.wav") { Write-Host "$n already exists. For a re-take, add b to the ID." -ForegroundColor Red; return }
  .venv\Scripts\python.exe scripts\capture_room_wav.py --seconds 200 --name $n --note $Note --reference
}
```

Then one line per take. Each runs 200 seconds and stops by itself.

**Music off** (nothing playing on the laptop):

```powershell
Start-Take "V1-nat" "no music, V1 alone, natural"
Start-Take "V1-ani" "no music, V1 alone, animated"
Start-Take "V2-nat" "no music, V2 alone, natural"
Start-Take "V2-ani" "no music, V2 alone, animated"
Start-Take "F+V1-nat" "no music, F and V1 talking"
Start-Take "F+V2-nat" "no music, F and V2 talking"
Start-Take "V1+V2-nat" "no music, V1 and V2 talking"
```

**Music on** (start track H at 66 % first, and leave it on repeat):

```powershell
Start-Take "V1-H" "H at 66, V1 alone, natural"
Start-Take "V2-H" "H at 66, V2 alone, natural"
Start-Take "F+V1-H" "H at 66, F and V1 talking"
Start-Take "F+V2-H" "H at 66, F and V2 talking"
Start-Take "V1+V2-H" "H at 66, V1 and V2 talking"
```

**Paste them one at a time**, when the next people are ready.

- **Alone** means only that person makes a sound. Everyone else leaves the room or
  stays silent: no laughing along, no "mm-hm".
- **Natural:** tell a story, describe a trip or a film. Not reading aloud.
- **Animated:** the same, with energy: laugh, vary the pitch, do impressions.
- **Pairs** just talk. Don't steer who says more; note it if one of them hardly
  spoke.
- **If something goes wrong** (someone else talks, a phone rings, wrong track),
  note the take and what happened, and record it again with a `b`:
  `Start-Take "V1-natb" "…"`. Never delete or rename the first one.
- `Ctrl+C` during a take saves nothing.

**Write down:** the room, seats, start time, anything odd per take, and who
hardly spoke.

## F. Between parts 1 and 2

1. Turn **repeat-one off** and set **Windows volume to 32 %** for up to 5 people
   (66 % for about 8). The mic stays at 34 %.
2. Tell everyone, including people who have just arrived:

   > "The recording is finished. From here on no audio is saved."

   Then read the re-run sheet's own notice (its section D).
3. Start the re-run by its sheet, from its section B. Nothing in part 1 changes
   its measures, coverage or readings.

## G. Part 3, optional — a first live look at M13-01 and M13-04

After the re-run has stopped, its logs are safe, and Claude has confirmed nothing
is left running:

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

## H. Afterwards — Claude

1. The founder's notes come first: any take to leave out is named, with its
   reason, **before** the scores are read.
2. On the M13 branch, with the canceller stage 1 used (the script refuses any
   other):

   ```powershell
   .venv\Scripts\python.exe scripts\m13_alone_or_not.py measure <takes>
   .venv\Scripts\python.exe scripts\m13_alone_or_not.py rule2 <file> --leave-out "<ID>=<reason>"
   ```

3. After two guests the script says `INCOMPLETE`. The values so far are recorded
   in FIELD-NOTES as they are; the cut, the rule and the takes still to come do
   not change because of them.
4. After four guests, the rule is read once, and the outcome is recorded whichever
   way it goes.

## I. Hard don'ts

- **Nobody is recorded without being told and agreeing** first.
- **Claude never starts or stops** a capture, the dashboard or the recorder.
- **No names** in file names, notes, documents or commits.
- **Recordings stay under `data/`**: never committed, never sent anywhere.
- **The dashboard doesn't run during part 1.**
- **The cut doesn't move**, whatever the first evening shows.
