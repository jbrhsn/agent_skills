# Video storyboard

The reader of `storyboard.md` is a smaller model or an editor who has not seen this conversation. Anything left open will be filled with a default, so every beat states what is on screen, where, when, how it moves and how to tell it is right. You decide the pictures; the script works out times, checks the result and draws the overview.

Everything for one video goes in `storyboard/` inside that video's folder:

| File | Written by |
|---|---|
| `storyboard.md` | you; `build` fills in times and the build guide |
| `storyboard.html` | `build`: a sketch of every beat, playing in time with the voice |
| `storyboard_assets.md` | `build`: what to collect, exact file names, where each one plays |
| `assets/` | the sounds and pictures, with licences in `credits.json` |
| `_work/` | word times |

## 1. Setup

Run `bash SKILL/scripts/setup.sh --check --for storyboard` as SKILL.md, section 2, shows.

**In a new conversation, or if a storyboard is there already:** `assets/tools/venv/bin/python SKILL/scripts/storyboard.py next --dir VIDEO/storyboard` prints where it stands and what comes next.

## 2. Gather

- **With or without a voice?** Ask if it is unclear. Without one, read `references/storyboard_no-voice.md` now: it replaces the word times below, and everything else stays the same.
- **Voiceover**, and its **script** if there is one. A `_work/manifest.json` from the voice or own-voice flow gives exact line starts. **Malayalam, Tamil and Hindi need both files,** because the local listener cannot follow them, and `font-display` and `font-body` set to `Noto Sans Malayalam`, `Noto Sans Tamil` or `Noto Sans Devanagari`.
- **Kind of video:** faceless, presenter on camera, screen recording, or short vertical. This decides the most, so ask if it is unclear. Raw footage goes through the edit flow first: it cuts it, writes the word times (skip `words`), and prepares clips and the footage for `camera` layers. Its `board` command runs `build` for you.
- **Frame:** `landscape` 1920x1080 (YouTube), `vertical` 1080x1920 (Shorts, Reels, TikTok) or `square` 1080x1080 (feeds), at 30 fps. For several frames make one storyboard each, `storyboard/`, `storyboard_vertical/`: boxes do not carry over.
- **Look:** three are ready in every frame: `whiteboard` (the first choice for explainers), `paper` and `editorial`. Show the user `SKILL/assets/looks/preview.jpg`, recommend one with a reason, and let them choose the look and the frame, unless they already have. Brand colours, a logo, reference videos or a visual direction file such as `youtube_visuals.md` come on top: change the `color-` and `font-` settings, not the look. A `video_style.md` (from the topic flow) goes further: look at the `video_style.png` beside it once, start with the look it names, take its Settings over the look's, and follow its Structure, Layout, Text, Motion, Sound and Never sections. The script, characters and objects are the user's own, never the original's.

- **An earlier film of the same channel?** `--kit NAME` with the `start` command below takes over its approved look, sounds and music level from `assets/kits/NAME/`. After a film is approved, offer to save its look: `assets/tools/venv/bin/python SKILL/scripts/storyboard.py kit --dir VIDEO/storyboard --name my_channel --beats 2,5,9` (`--files`, `--without`, `--music-level 2%`). Check that nothing private and no face is in it.
- **`video.json`** in the video's folder is optional: `names` (their spelling), `private` (words that must never be shown or said), `music_level` such as `"2%"`, `look` or `kit`. `start` takes its defaults from it and `build` checks against it.

Read the whole script before planning anything. Then time the words (only with a voice):

```bash
assets/tools/venv/bin/python SKILL/scripts/storyboard.py words --dir VIDEO/storyboard --audio VIDEO/voiceover/voiceover.wav --script VIDEO/script.md --manifest VIDEO/voiceover/_work/manifest.json --language English
```

Leave out `--script` and `--manifest` if there are none; it then writes a transcript for the user to correct, and you run it again with that file as the script.

## 3. The look and the opening, then stop

Set up the storyboard in the look and frame the user chose:

```bash
assets/tools/venv/bin/python SKILL/scripts/storyboard.py start --dir VIDEO/storyboard --look whiteboard --frame landscape --title "Title of the video"
```

For a film without a voice add `--no-voice`. It writes the settings with approved colours, copies the sounds that belong to the look, and names an example: finished beats in that look and frame. Read the example and `references/storyboard_quick.md`: together they are enough for a normal film. Open `references/storyboard_direction.md` only when you choose or change a look, or have no idea for a picture; `references/storyboard_format.md` only for an option the page does not explain (crops, close-ups, music cues, footage). Use the example's boxes, text sizes and moves as your starting layouts, and find your own pictures for this script. A picture from `SKILL/assets/looks/media/` that fits can be copied to `VIDEO/storyboard/assets/`; `start` copies only the sounds of that look; the other sounds there are free to use too. One without an entry in `credits.json` was made with these skills and needs no credit. (For a calm ink-drawing look without an example, write the settings by hand with `look: line`.)

Then, with `stage: sample` still in the settings, write the look and the 3-5 beats of the opening. Make their drawn pictures and sounds (step 5) so the sample shows the real style. Run `build`, open the `.html` for the user if you can, and ask about the colours, drawing style, amount of motion and sound. **Wait for their answer.** Changing the look after forty beats means redoing forty beats.

## 4. The whole storyboard, then stop

Remove `stage: sample` and write the remaining beats. Work through the script in order and in stretches of about ten beats, running `build` after each stretch with `stage: sample` still set, and once without it at the end:

```bash
assets/tools/venv/bin/python SKILL/scripts/storyboard.py build --dir VIDEO/storyboard
```

- `FIX` lines are mistakes that would break the build. Nothing is written until they are gone.
- `CHECK` lines are judgement calls. Fix each one or have a reason; tell the user about any you leave.
- Look at the pages: screenshot `storyboard.html` if you have a browser tool (`storyboard.html#t=12.5&only` shows the frame at 12.5 s), and check that text and pictures do not collide and that neighbouring beats look different.

Then reread `storyboard.md` as the builder would, knowing nothing else. Wherever you would have to guess, write the answer in. Give the user the `.html` and wait for approval. `CHECK` lines about an empty screen or a small thing alone are what users notice first; solve them.

## 5. Assets

Get each file in this order, and give it a row in the Assets table:

1. **Draw it** as SVG: diagrams, icons, simple figures, stickers, interface mock-ups. Draw all of them in one style, with the palette's colours. For scenery, a realistic object or a cut-out photo that simple SVG cannot carry, check whether an available skill makes such pictures (SKILL.md, "Help from other skills"): ask for a PNG with a see-through ground for things, in the frame's size for backdrops, saved into `assets/`. If there is none, simplify the picture or go on to 3.
2. **Make the sound** with the sounds flow, or go on to 3. The sounds that came with the look are often enough.
3. **Find it free:** `assets/tools/venv/bin/python SKILL/scripts/storyboard.py find "door slam" --kind audio` (or `--kind images`), then `assets/tools/venv/bin/python SKILL/scripts/storyboard.py fetch ID --kind audio --dir VIDEO/storyboard --as sfx_door_slam.mp3`. Only CC0 and CC BY are offered, and the credit is recorded. You cannot hear a sound, so ask the user to listen to what you picked. Look at every picture before using it.
4. **Ask the user:** real footage, photos of real people or places, music, and anything you could not find. Set `how` to `user: what to look for`.

Logos come from the brand's own site or the user, never drawn or generated. Do not take images or sounds from anywhere else without the user's say-so. After files arrive, run `build` again; `storyboard_assets.md` shows what is still missing.

## 6. Hand over

Tell the user: the length and number of beats, what they need to collect, any `CHECK` left open, and that `storyboard.md` is enough on its own for the builder. The render flow builds and renders the video from this folder as it is. For HyperFrames by hand, copy it to the project root as `STORYBOARD.md` with the `assets` folder; its Storyboard tab reads the file as it is.

If the voiceover is recorded again, run `words` and `build` again. Cues are tied to spoken words, so the times follow. `music 8.4s` cues do not: check them again.
