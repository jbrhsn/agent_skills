# The storyboard on one page

Enough for a normal film. `references/storyboard_format.md` has every option, `references/storyboard_direction.md` how to choose pictures, looks and sounds; open them only for what is missing here.

A film is settings, `## Look`, beats, `## Assets`. `start` writes the settings. One whole beat:

```markdown
## Beat 1: The AI goes away

- transition_in: cut
- background: ground
- voiceover: "Then the AI was taken away, and they sat a test."
- scene: The chat window leaves the chart and only the bar is left
- focus: the empty space where the chat window was
- done: after 1.5s only the bar and its label are on screen

| layer | kind | content | box | style |
|---|---|---|---|---|
| bar | rect | practice bar | 30 26 14 36 | fill=ai |
| label | text | Practice: +48% | 26 13 22 11 | size=6; fill=ink; font=display; weight=800 |
| chat | image | img_chat_window.svg | 60 18 30 40 | |

| at | time | layer | move | sound |
|---|---|---|---|---|
| "taken away" | | chat | slide-out-right 0.4s | sfx_whoosh_soft.mp3 vol=0.2 |
| "sat a test"+0.2s | | bar | dim | - |

Notes for the builder: what the picture means, what must match an earlier beat.

## Assets

| file | what | how |
|---|---|---|
| img_chat_window.svg | Chat window in ink lines | draw |
| sfx_whoosh_soft.mp3 | Short soft whoosh | sfx: whoosh 0.4s |
```

`how` is `draw`, `sfx: ...`, `find: ...` or `user: ...`. Leave `time`, `start`, `duration` and `poster` to `build`: it writes them into your file, so read a row again before you change it.

## Rules

- `voiceover` is copied word for word; all beats together are the whole script, in order. A beat is one idea, 3-9 s (vertical 1.5-4 s). End it where the voice pauses. Without speech: `voiceover: none` and `- hold: 2s`.
- `box` is `x y width height` in % of the frame, from the top left. Keep text 5% away from the edges. Layers are listed back to front.
- `size` is % of the frame height: hero number 8-14, line 5-7, label 2.4 or more. A line holds about `box width px / (size px x 0.54)` characters, and its box is at least 1.3 x `size` high.
- Colours are names from the settings (`color-ai` is `ai`), 4-6 in all, one meaning each.
- `at`: `start`, `end`, `"words"` spoken in this beat (`#2` for the second time), `after "words"`, each with `+0.5s` or `-0.2s`.
- A layer with an entrance is hidden until then; any other is there from the start. Everything leaves with the transition.
- `sound`: a file with `vol=0.15` to `0.35`, `fit` if it lasts as long as its move, or `music: stop` / `resume`.
- Music under a voice: `music-level: 2%` in the settings.

## Kinds

`text` (`<br>` breaks, `*word*` accents), `rect`, `circle`, `line`, `image`, `video`; `same` with content `3.chat` (layer `chat` as beat 3 left it); `camera` with `main`, `room`, `person` or `empty` (needs the edit flow). Ready-made:

- `bars`: `Practice = +48% ai; Test = -17% alone`. `trend`: `Mon = 3; Tue = 5`. `chat`: `me: Hi?; ai: Hello`. Bring one in with the cue `add item=2`, and `shown=0` in the style.
- `arrow`: `dir=right`, `bend=25`. `figure`: `point happy`; poses stand, walk, wave, point, think, cheer, shrug, hold, sit, slump; faces calm, happy, sad, worried, cross; box 0.73 times as wide as high in pixels.

## Moves

- In: cut-in, fade-in, rise-in, drop-in, pop-in, slide-in-left, slide-in-right, wipe-in, draw-in, type-in, words-in, speak-in, lift-in, grow-up, grow-down, grow-right, count-up
- Change: `move-to 0.6s box=10 20 30 40`, `text-to text="New"`, `color-to fill=ai`, dim, undim, strike, highlight, pulse, shake, `add item=2`, `pose-to pose=cheer happy`, `walk-to 1.5s box=...`, `view-to 0.8s box=...` on layer `frame` (camera)
- Out: cut-out, fade-out, slide-out-left, slide-out-right, drop-out, shrink-out, lift-out
- Between beats: cut, carry (`same` layers stay in place), crossfade, push-left, push-up, wipe-left, zoom-through, color-flood, dip. Use 2-4 besides cut and carry.

## What makes it good

- Show the thing the voice names, or its change. If the picture would fit ten other films, look again. Words large on screen in at most one beat in six; never print the narration.
- Never show a number, name or quote the script does not have. Label invented examples "Illustration".
- The screen is never empty, and no small thing stands alone for more than 2.5 s: the next arrives as the last one leaves. Something changes every 2-5 s, on the word that names it.
- A card arrives with its first words, never empty and waiting for them.
- Vary the layout. One thing moves at a time. Every sound has a visible cause; a riser only under something that builds.
- Vertical: stack things, keep the bottom 20% and the right 12% free, and captions (on by default) need `12 64 76 12`. Over footage, `captions-style: kinetic` shows two to four large words at a time, at `15 61 70 13`; see `references/storyboard_format.md`.
- Draw all SVG in one style and line width, `viewBox` in the shape of the box, no text inside.
