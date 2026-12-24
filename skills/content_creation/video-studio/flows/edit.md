# Video editing

The words decide the cut, the cut decides the times, and everything else is built on those times. So the order is fixed: understand, cut, direction board, then build. Nothing slow runs before the user has approved what it is made from. The scripts measure and render; you decide what stays, what the film is about and what the viewer sees.

**Five approvals belong to the user: the cut (step 3), the direction (step 4), the sample, every beat, and the draft (step 6).** Approve only what the user said yes to in this conversation. `raw/` is only ever read.

This flow prepares footage. The pictures and the film are made by others: topic (reference style), sounds, storyboard and render. **Does the user want only the cut**, without graphics, music or subtitles? Then stop after step 3 with `assets/tools/venv/bin/python SKILL/scripts/edit.py approve --dir VIDEO cut --only`: it writes `final_cut.mp4`, the approved cut in full size with the cleaned voice.

| In the video's folder | What it is |
|---|---|
| `raw/` | what the user gives: footage, sound, `.txt` or `.md` notes, reference videos; `raw/pickups/` for what you ask for later |
| `edit/footage.md`, `transcript.md` | what is there, and what is said |
| `edit/cut.md` | yours: what stays, in which order, what goes and why; `rough.mp4` is the result, `spoken.md` its exact words, which the storyboard's `voiceover` lines copy |
| `edit/direction.md`, `direction.html` | yours, and the board made from it for the user |
| `reference/` | the style of a reference video |
| `storyboard/`, `production/` | as in those flows |

## 1. Setup

Run `bash SKILL/scripts/setup.sh --check --for edit` as SKILL.md, section 2, shows.

**Going on with a video that was begun before**, or in a new conversation: `assets/tools/venv/bin/python SKILL/scripts/edit.py next --dir VIDEO` first. It prints where the video stands, the next step and the only files to read. Trust it, and do not read the rest again.

## Keep it cheap

A conversation is read again at every step, so its length costs more than anything else.

- Read a reference only when its step begins, and look at pictures together, in one step. Never open single frames when there is a sheet.
- Join commands that do not need a decision between them. Run what takes over a minute in the background. Wait for its own message that it is done; never write a loop that searches the process list for it, because such a loop finds itself and runs forever.
- At the two places where a command suggests a **new conversation**, tell the user and give them its sentence. They may also just go on.
- Once the direction is approved, a smaller model can build: see "A smaller model for the building part" in the render flow.
- Collect all changes the user wants, make them together, and render once.

## 2. Sort and understand

```bash
assets/tools/venv/bin/python SKILL/scripts/edit.py start --dir VIDEO --language English
```

It sorts the files and numbers every word; pauses, repeats and sounds without words are listed. Look at `edit/_work/footage.jpg`. Correct a wrong kind with `assets/tools/venv/bin/python SKILL/scripts/edit.py kind --dir VIDEO f2 screen`, then `start` again. Read every note in `raw/`. Then:

- **`video.json`** in the video's folder, optional, holds what the user settled for this video: `{"names": ["Evenrow"], "private": ["a name nobody may see"], "music_level": "2%", "kit": "my_channel"}`. Offer to write it when there are names Whisper mishears or things that must not be shown; `words` and the storyboard's `build` then watch for them.
- **Reference videos come first.** For each: `outlier.py` of the topic flow with `--style-only`, output in `VIDEO/reference/` (it can run while `start` runs), following its section "Only the style". Everything after this uses that `video_style.md`.
- **Look for private things** in screen recordings: history, bookmarks, mail, names, balances, keys. Write down where and when. They must not reach the film.
- **Ask the user** only what the footage does not answer: the frame (landscape, vertical, square) and, if there is no reference, the look.
- **Words heard wrongly:** correct them in `edit/transcript.md` and run `assets/tools/venv/bin/python SKILL/scripts/edit.py words --dir VIDEO`. If you are not sure what was said, ask with the time (it stands before each line that `words` and `cut` print); never guess. `NOT UNDERSTOOD` and `SPEECH MAY BE MISSING` always go to the user.

## 3. The cut, then stop

Read `references/edit_cutting.md`, write `edit/cut.md` and run:

```bash
assets/tools/venv/bin/python SKILL/scripts/edit.py cut --dir VIDEO
```

Read the final text it prints as a viewer would: every sentence whole, nothing twice, the meaning unchanged. Solve `CHECK` lines by moving cuts to pauses.

Give the user `edit/rough.mp4` (small on purpose; it already has the cleaned voice), `voice_before.m4a` and `voice_after.m4a`, and name what you removed besides mistakes. **You cannot hear; they must listen. Wait for their answer.** Everything after this is built on these times, so a change now costs seconds and later costs minutes. After a yes:

```bash
assets/tools/venv/bin/python SKILL/scripts/edit.py approve --dir VIDEO cut
```

It makes the cut in full size from the originals and prints where the face is. Footage without speech, such as a silent screen recording, has no words: give times in `cut.md`, or leave it out of the cut and use it as a clip.

## 4. Storyboard and direction board, then stop

With a presenter, first see what the room can become. For recordings read `references/edit_screen.md`:

```bash
assets/tools/venv/bin/python SKILL/scripts/edit.py rooms --dir VIDEO --at 12                                    # one moment in several rooms
assets/tools/venv/bin/python SKILL/scripts/edit.py activity --dir VIDEO f1                                      # where a screen recording changes
assets/tools/venv/bin/python SKILL/scripts/edit.py clip --dir VIDEO f1 --from 10.2 --to 15.6 --speed 1.35 --crop "30 13 26 22" --as video_search.mp4
```

Look at `rooms.jpg`: clean hair and hands? A busy, bright or untidy room is better `dim` or `soft`; a good one stays (`real`). Then read `references/edit_direction.md` and:

1. Write the storyboard with the storyboard flow: `voiceover: ../edit/voice.wav`, `stage: sample`. Skip its `words` and `build`. For a film under a minute write all beats. For a longer one the opening and one beat of each kind of picture the film will use (presenter with cards, presenter beside something, presenter before a drawing, full graphic, recording); a sample may skip passages between them. Draw the pictures and make the sounds they need. Write `edit/direction.md`, and `edit/footage_needed.md` if something has to be filmed.
2. `assets/tools/venv/bin/python SKILL/scripts/edit.py board --dir VIDEO --room soft` (the room you recommend; without a presenter leave `--room` out). It builds the storyboard, makes one finished picture of each beat and writes `direction.html`. Only one moment of each beat is cut out for this, so it is quick.
3. Look at the sheets it names, together. Fix what collides, is cut off or covers a face, and run `board` again; it renews only what changed. Then `assets/tools/venv/bin/python SKILL/scripts/edit.py check --dir VIDEO`: a beat that ends inside running speech must end at a pause instead, already in the sample. It also lists what would stop the clips, such as beats without footage.

Give the user `direction.html` and ask about the look, the room and the text. If footage is needed, name each file and its place in `raw/pickups/`. **Wait for their answer.** After a yes: `assets/tools/venv/bin/python SKILL/scripts/edit.py approve --dir VIDEO direction`. It prints a sentence for a new conversation; pass it on.

**While the user looks at the board**, let `assets/tools/venv/bin/python SKILL/scripts/edit.py prepare --dir VIDEO` run in the background (step 5). What it makes for these beats is kept when the storyboard grows.

New files in `raw/pickups/`: `sort`, then `clip` or `cut`.

## 5. The whole storyboard and its footage

Write the remaining beats, remove `stage: sample`, run the storyboard's `build`, solve `FIX` and `CHECK` lines. `assets/tools/venv/bin/python SKILL/scripts/edit.py check --dir VIDEO` then names beats that end inside running speech; part them at one of the pauses it lists, or the clip sounds cut off. Then `assets/tools/venv/bin/python SKILL/scripts/edit.py board --dir VIDEO` for a still of every beat, and look at the sheets: text on a face, words that are hard to read, many beats in a row that look the same. `build`, `check` and `board` may run while `prepare` works. The user's yes to the direction covers these beats; they see them next as clips. Tell them only about words on screen that they did not say.

```bash
assets/tools/venv/bin/python SKILL/scripts/edit.py prepare --dir VIDEO                 # in the background
```

It makes one short file for every beat that shows the presenter, and only what that beat shows. Run it again after any change: beats whose footage did not change keep their file, even when they move in time, so a small change of the cut takes about a minute or less. Cutting out the person takes about 0.4 s per picture on a graphics chip and ten times that without; it prints the number and the time first: **tell the user**. If hair or hands look rough or flicker in the clips, `prepare --beats 5 --fine` uses the larger model size there, twice as slow.

**The sample does not wait for the whole film:** `prepare --beats 1-4` makes the footage of those beats first; the plain command then makes the rest. While clips are being rendered, `prepare` pauses by itself. Beats without the presenter need no `prepare` and can be rendered at any time.

## 6. Build

Follow the render flow from its step 2: sample, every beat, draft, final, with its approvals. A change goes to its source:

| Wanted | Change | Then |
|---|---|---|
| other words, tighter pauses, another order | `cut.md` | `cut`, storyboard `build`, `prepare`, `clips`; only the beats it touches are made again |
| another room | nothing | `prepare --room dim` |
| the person before a graphic | `storyboard.md` | `build`, `prepare` |
| zoom, crop or blur of a recording | `clip` | `build` |
| a sound or its volume | `storyboard.md` | `build`; the clip keeps its picture, so this is quick |
| everything else | `storyboard.md` | `build` |

Run `assets/tools/venv/bin/python SKILL/scripts/edit.py check --dir VIDEO` before the final film. Tell the user what you looked at and what only they can judge: voice, sound level, pace.

After the final film, `assets/tools/venv/bin/python SKILL/scripts/edit.py clean --dir VIDEO` lists the work files that can be made again, often more than 1 GB. Show the user the list, and only after their yes run it with `--yes`. The raw footage, the cut, the clips and the film are never in it.
