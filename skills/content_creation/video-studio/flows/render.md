# Video production

`storyboard.md` decides what is on screen. The script builds every standard layer, move, transition and sound from it, so you write code only for custom drawings. It also has four looks (`line`, `whiteboard`, `paper`, `editorial`), charts, chat windows, arrows, a stick figure with poses, a camera, captions, and vertical and square frames, all set in the storyboard. Your work is to look at what comes out, fix it, and carry the user's decisions.

**Three approvals belong to the user: the sample, every beat, and the draft of the film.** Do not read scripts, logs or `status.json`; the commands print what matters. Run `approve` only for what the user said yes to in this conversation. The script refuses to go on without it. Never edit `status.json`.

Everything for one video goes in `production/` inside that video's folder:

| File | What it is |
|---|---|
| `review.html` | plays each clip beside its sketch; the user approves or writes changes there |
| `clips/beat_01.mp4` ... | one clip per beat |
| `draft.mp4`, `final.mp4`, `final.srt` | the whole film |
| `custom/` | your code for single beats, if any |
| `_work/` | page, sheets to look at, logs, `status.json` |

## 1. Setup

Run `bash SKILL/scripts/setup.sh --check --for render` as SKILL.md, section 2, shows.

## 2. Check

**In a new conversation:** `assets/tools/venv/bin/python SKILL/scripts/produce.py next --dir VIDEO/production` prints where the film stands, what is running and how long it still takes, and the next step. Read nothing else first.

There must be a storyboard the user approved, in `VIDEO/storyboard` (`--storyboard` for another place). If there is none, make it first with the storyboard flow.

```bash
assets/tools/venv/bin/python SKILL/scripts/produce.py check --dir VIDEO/production
```

For a direction board, before any clip: `assets/tools/venv/bin/python SKILL/scripts/produce.py stills --dir VIDEO/production [--beats 1-4]` writes one finished picture of each beat to `_work/stills/` and keeps those that did not change. The presenter may still be a single picture there; clips need the footage from `prepare`.

`FIX` lines must be solved first: a missing picture, footage that the edit flow has not prepared, or a `drawing` layer that needs code (read `references/render_custom.md`). `NOTE` lines are files the film can start without, such as music; tell the user.

## 3. Sample, then stop

Render the opening three or four beats and, if the storyboard goes on after them, one of the busiest ones that `check` names (26 in this example):

```bash
assets/tools/venv/bin/python SKILL/scripts/produce.py clips --dir VIDEO/production --sample 1-4,26
```

Look at every sheet in `_work/sheets/` (step 6). Then give the user `review.html` and ask about look, motion, pace and sound. If the film has music, `sample_with_music.m4a` lies beside it, up to 20 s of the sample with the music under the voice: ask whether its level is right (`music-level` in the storyboard's settings), so that it is settled before the whole film. If the music file is still missing, ask for it now. **Wait for their answer.** You cannot hear: ask them to listen, and never say that the sound is good.

## 4. All clips, in batches

```bash
assets/tools/venv/bin/python SKILL/scripts/produce.py approve --dir VIDEO/production 1-4,26       # what the user approved
assets/tools/venv/bin/python SKILL/scripts/produce.py clips --dir VIDEO/production                # what is missing or out of date, up to 150 s of film at once
```

A run takes about 2-3 s per second of film; run it in the background when it is long. Look at the overview sheets it names, in one step, then at the single sheets of the beats it lists, and fix what is wrong before starting the next. **Show the user the review page once, with all beats on it,** and ask for all changes in one message: every extra round costs more than the changes in it. Make the changes together too. They can answer in any words, or paste the message the page makes:

- "Approve beats 5-9" → `assets/tools/venv/bin/python SKILL/scripts/produce.py approve --dir VIDEO/production 5-9`
- "Change beat 10: ..." → `assets/tools/venv/bin/python SKILL/scripts/produce.py change --dir VIDEO/production 10 "their words"`, make the change (step 5), then `clips` again and show it.

Only what changed is made again. If only the sound changed, the picture stays as it is and the clip is ready in seconds (`--redraw` draws it anyway). A beat that looks or sounds different needs a new approval; one that comes out the same keeps it.

## 5. Making a change

Change the source, never the rendered clip.

| Wanted | Where |
|---|---|
| Words, place, size, colour, timing, move, transition, sound, volume | the beat in `storyboard.md`, then the storyboard flow's `build` |
| The look, captions, frame size | the settings at the top of `storyboard.md`; this changes every beat, so agree on a new sample first. Another frame size needs new boxes |
| A picture | its file in `storyboard/assets/` |
| A motion the storyboard has no word for, a custom drawing | `custom/` (read `references/render_custom.md`) |
| Spoken words or their pace | record the line again, then the storyboard flow's `words` and `build` |

A `same` layer copies an earlier beat, so changing it there changes it in the later beats too. `status` shows which beats that affects; tell the user.

## 6. Looking at the clips

For four beats or more, `clips` writes `overview_1.jpg` ...: one row for each beat, up to 5 pictures of what has arrived, last the one it ends on. It also names the beats that need their own sheet, `beat_12.jpg`, with up to 12 pictures including the middle of its moves. For fewer beats look at their own sheets. Open others only if the overview raises a doubt. Read each beat's `done` line in the storyboard and check:

- Everything the line names is there, readable, and nothing else.
- Words fit, nothing collides or is cut off by the frame, unless the storyboard says so.
- The first picture follows from the last one of the beat before; `same` layers have not jumped.
- Captions, if on, cover nothing. Parts of a figure or chart are whole: no limb, label or bar is cut off.
- What stands on the ground still stands there after it moved or changed size, and parts that belong together touch.
- It is not empty while the voice talks, unless the storyboard says so.

Solve each `CHECK` line or have a reason and tell the user. Then state plainly what you looked at: sheets are stills, not the clip in motion.

## 7. The whole film, then stop

**A film without a voice** (`voiceover: none` in the storyboard) goes through the same steps. Its clips already play their part of the music, because the pictures are timed to it, so get the music before the sample. If the music is changed later, render the clips again (`clips --beats 1-9`); beats whose picture and effects stay the same keep their approval. There is no `final.srt`.

When every beat is approved:

```bash
assets/tools/venv/bin/python SKILL/scripts/produce.py film --dir VIDEO/production
```

It joins the approved clips from almost lossless copies in `_work/masters/`, so nothing is drawn twice, checks that every picture is in its place and writes `draft.mp4` with music, already in the final quality. Beats without such a copy are drawn again and compared with their clip. If the music file is still missing, ask the user for it now. **Ask them to watch the draft from start to end** for flow, music level and pace. Changes go back to step 5.

Music too loud or too soft: `music-level: 2%` in the storyboard settings, then `build` and `film`; the clips stay approved, and if no picture changed only the sound of the draft is written again, in seconds. The number is percent of the music file's own level, as users mean it. For a talking film start at about 2%.

## 8. Final

```bash
assets/tools/venv/bin/python SKILL/scripts/produce.py approve --dir VIDEO/production film          # after the user approved the draft
assets/tools/venv/bin/python SKILL/scripts/produce.py final --dir VIDEO/production
```

`final` takes the approved draft as it is and adds the subtitles. Tell the user the path, length, size and loudness it prints, that `final.srt` holds the subtitles (if there is a voice), and the credits listed at the end of `storyboard_assets.md`, if any.

`assets/tools/venv/bin/python SKILL/scripts/produce.py clean --dir VIDEO/production` lists work files that can be made again; after the user's yes, `--yes` deletes them. Clips and masters stay.

## A smaller model for the building part

Steps 4 to 8 follow fixed rules, so a smaller, cheaper model can do them once the user has approved the sample. Offer it for films of about ten beats or more. Give it: the video's folder, `flows/render.md` with SKILL.md, and "run `next`, then go on". It must not approve anything itself. Before the user sees the result, the stronger model looks at the overview sheets, the beats named beside them, the open `CHECK` lines and every beat the user asked to change. Choosing pictures, the cut and the direction stay with the stronger model.

If a render fails, read `_work/render.log`. If `film` says a beat does not look like its approved clip, compare that beat's pictures in `_work/frames/` with the clip: custom code that breaks the rules in `references/render_custom.md` is the usual cause. If it says the film is not made of the approved clips, render the named beats again with `--redraw`. Never raise the limit in the script.
