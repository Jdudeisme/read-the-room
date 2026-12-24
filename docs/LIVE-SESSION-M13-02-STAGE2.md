# Recording visits — M13-02 stage 2 — run sheet

**Status: approved by the founder, 2026-12-24**, with all four guests in one
evening (section A). A test of its own, separate from the M12-09 re-run. No visit
has been recorded yet.
Human-run on JPad by the founder. Claude never starts or stops a capture.

**Why.** Stage 1 (FIELD-NOTES 2026-12-24) separated the founder alone from one
group of four, and fixed the cut at **0.8913**. It had one solo voice and no
pairs. This records other voices, alone and in pairs. The rule is in
`docs/M13-02-PLAN.md` and its scoring is in `scripts/m13_alone_or_not.py`, both
committed before any of these takes exist.

**The visits:**

| visit | who is there | takes | about |
|---|---|---|---|
| one guest | founder + 1 | 5 | 25 min |
| two guests | founder + 2 | 12 | 1 hour |

Any mix, on any days, until **four different guests** are in. **At least one visit
must have two guests**: otherwise every pair would include the founder's voice,
the only one stage 1 knew. The script gives no verdict before both are met.

RTR is **off** throughout. A second stream on this mic changed voice distances
on 2026-09-06.

## A. Decided (founder, 2026-12-24)

1. This runs separately from the M12-09 re-run, in either order.
2. One-guest visits count; at least one two-guest visit is required.
3. The rule and the cut are unchanged.
4. **The plan is one evening: two two-guest visits back to back**, V1 and V2, then
   V3 and V4. 24 takes, about 2 hours. Pairs across the two groups aren't needed.
   - The second group can arrive about an hour later, and hears section D and
     agrees before its first take.
   - Whoever isn't talking waits in another room with the door closed.
   - Scoring waits until all takes are recorded: running the models during a
     capture could disturb it. So the early stop in section G applies only if the
     guests end up spread over several days.
   - If a guest cancels, the takes that were recorded count, and the missing guest
     comes another day.

## B. Preflight — Claude, before anyone arrives

1. Any build will do: these takes don't run RTR, and the capture script is the same
   on the M13 and M12-10 step 2 branches.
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

## D. What to tell the guests

> "I'd like to record you talking for a few minutes at a time, alone and with
> someone else, to teach my system to tell one person from two. **This saves the audio.** It stays on this laptop and I keep it while
> I'm building. It isn't transcribed or shared, and I label it by number, not
> name. You can stop at any time and I'll delete your takes. Is that OK?"

Everyone who will be heard must agree. If anyone doesn't, don't record. If someone
asks later for their takes to be deleted, they are.

Guests are **V1**, **V2** and so on in every name and note; the founder is **F**.
**Numbers carry on across visits:** a new guest gets the next free number, and a
guest who comes back keeps theirs. Who is who is not written down in the project.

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

Then one line per take. Each runs 200 seconds and stops by itself. The lines below
say V1 and V2; Claude gives them with the visit's own numbers.

### A visit with one guest

**Music off** (nothing playing on the laptop):

```powershell
Start-Take "V1-nat" "no music, V1 alone, natural"
Start-Take "V1-ani" "no music, V1 alone, animated"
Start-Take "F+V1-nat" "no music, F and V1 talking"
```

**Music on** (start track H at 66 % first, and leave it on repeat):

```powershell
Start-Take "V1-H" "H at 66, V1 alone, natural"
Start-Take "F+V1-H" "H at 66, F and V1 talking"
```

### A visit with two guests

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

### Every visit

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

## F. Before anyone leaves

1. Turn **repeat-one off** in Spotify, and set the Windows volume back.
2. Tell Claude the visit is done, with the notes. Claude checks that every take is
   there, has the right length and isn't silent, by the files' numbers only. No
   voice distance is computed. A take that failed can then be repeated on the spot.

## G. Afterwards — Claude

1. The founder's notes come first: any take to leave out is named, with its
   reason, **before** the scores are read.
2. On the M13 branch, with the canceller stage 1 used (the script refuses any
   other):

   ```powershell
   .venv\Scripts\python.exe scripts\m13_alone_or_not.py measure <takes>
   .venv\Scripts\python.exe scripts\m13_alone_or_not.py rule2 <file> --leave-out "<ID>=<reason>"
   ```

3. Each visit is scored after it. Until there are four guests and a two-guest pair
   the script says `INCOMPLETE`, and good values so far decide nothing. The cut,
   the rule and the takes still to come don't change because of them.
4. **One early stop, because it can only be a no:** if a guest talking alone
   without music reads over the cut, condition 1 has failed and no later take can
   repair it. The founder can stop there, and the outcome is Dropped. Nobody else
   needs to be asked.
5. Otherwise the outcome is read once everyone is in, and recorded whichever way it
   goes.

## H. Hard don'ts

- **Nobody is recorded without being told and agreeing** first.
- **Claude never starts or stops** a capture, the dashboard or the recorder.
- **No names** in file names, notes, documents or commits.
- **Recordings stay under `data/`**: never committed, never sent anywhere.
- **The dashboard doesn't run during these takes.**
- **The cut doesn't move**, whatever the first visits show.
