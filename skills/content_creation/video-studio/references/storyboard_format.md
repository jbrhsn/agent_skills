# storyboard.md

On this page: a whole example, Settings, Beats, Layers (kinds, ready-made parts, footage, styles), Cues (times, moves, sounds, transitions), Assets.

Copy this shape. HyperFrames reads the same file, so keep the headings and the `- key: value` lines as they are.

````markdown
---
title: Kids vs AI
type: faceless explainer
format: 1920x1080
fps: 30
voiceover: ../voiceover/voiceover.wav
message: Good practice with AI is not the same as learning
audience: parents of school-age children
arc: Surprise, why it happens, what works, what to do tonight
style: ink line drawings on warm paper, flat colour, no shading
music: music_bed.mp3
font-display: Nunito
font-body: Nunito
color-ground: "#F6F1E7"
color-ink: "#22252B"
color-ai: "#C26A00"
stage: sample
---

# Kids vs AI

## Look

What the style is and why it suits the subject. How things are drawn. What each colour means. What never appears.

## Beat 1: The AI goes away

- transition_in: cut
- background: ground
- voiceover: "Then the AI was taken away, and they sat a test."
- scene: The chat window leaves the chart and only the bar is left
- focus: the empty space where the chat window was
- done: after 1.5s nothing but the bar, its label and the zero line is on screen

| layer | kind | content | box | style |
|---|---|---|---|---|
| zero | line | zero line of the chart | 20 62 60 0.5 | fill=ink |
| bar | rect | practice bar | 30 26 14 36 | fill=ai |
| label | text | Practice: +48% | 26 15 22 9 | size=6; fill=ink; font=display; weight=800 |
| chat | image | img_chat_window.svg | 60 18 30 40 | |

| at | time | layer | move | sound |
|---|---|---|---|---|
| "taken away" | | chat | slide-out-right 0.4s | sfx_whoosh_soft.mp3 |
| "taken away" | | - | - | music: stop |
| "sat a test" | | bar | dim | - |

The chat window is the AI. It must leave completely, so the viewer feels it is gone.

## Assets

| file | what | how |
|---|---|---|
| img_chat_window.svg | Chat window drawn in ink lines, two empty message bubbles | draw |
| sfx_whoosh_soft.mp3 | Short soft whoosh | sfx: whoosh 0.4s |
| music_bed.mp3 | Calm, curious bed, about 90 bpm, no vocals | user: "calm curious piano" |
````

`build` writes `start`, `duration`, `poster`, the `time` column, the film's `duration` and the "Build guide" section. Leave them out or empty; edits to them are overwritten.

## Settings

- `color-NAME`: at least `ground` and `ink`. Name the others by meaning (`ai`, `alone`), not by hue.
- `safe`: margin for text in % (default 5). `max-still`: longest time without a change in seconds (default 5; use 3 for shorts).
- `stage: sample` allows a storyboard that covers only part of the narration.
- `look`: `line` (default), `whiteboard`, `paper` or `editorial`; see `references/storyboard_direction.md`. Each brings its own fonts unless you name them.
- `captions`: `on` or `off`. Left out, a vertical film has them and others do not. `captions-color` names the colour of the word being spoken. Keep words and charts out of the captions: % of the frame `12 64 76 12` in vertical, `8 82 84 14` in square, `15 84 70 12` in landscape.
- `captions-style: kinetic`: for footage. Two to four large words at a time, white with a dark edge, each lighting up when it is spoken, in the display font. They stand at `15 61 70 13` in vertical. `captions-key: full, nine days` lifts these spoken words in the colour of `captions-color`.
- `captions-top: 66`: another height for the upper edge of the captions, in % of the frame, for the whole film.
- `music-level`: how loud the music is under the voice, in percent of the music file's own level, for example `2%`. The mixer works out the rest. It means what a user means by "the music at 2%". Only with a voice.
- `music-volume`: the older way, a factor on the usual level of the music, for example `0.5`. The mixer first brings every track to the level of the voice, so a quieter file changes nothing; this does. Use one of the two, not both.
- `voiceover` is relative to the storyboard folder; `none` is a film without a voice (see `references/storyboard_no-voice.md`).

## Beats

- **voiceover** is copied word for word. All beats together contain the whole script, in order. For a beat without speech write `voiceover: none` and `- hold: 2s`, or `- hold: until music 9.8s`; in a film with a voice, the voice must actually pause there, or the beat comes after the end (a `camera` layer has no picture there).
- **background** is a colour name. **done** is something a person can see in a still or count, not a feeling.
- **view** (optional) is the part of the picture that fills the frame when the beat starts, `x y width height`: a close-up without redrawing anything. After `carry` the camera stays where it was.
- Lines under the tables are notes for the builder: what the picture means, what must match an earlier beat, how a drawing looks.

## Layers

Back to front. `box` is `x y width height` in % of the frame from the top left.

| kind | content |
|---|---|
| `text` | the exact words; `<br>` breaks a line |
| `rect`, `circle`, `line` | what it stands for; `fill` gives its colour |
| `image`, `video` | a file name from the Assets table |
| `drawing` | something built in code: say what, how many, how arranged. Prefer an SVG when the exact shape matters |
| `camera` | the presenter's footage: `main` as graded, `room` in the chosen background, `person` cut out, `empty` the room without them |
| `same` | `3.chat`: layer `chat` as it looked at the end of beat 3. Give a box only to change its place |

Ready-made parts, drawn and animated for you. Prefer them to boxes built by hand:

| kind | content | style |
|---|---|---|
| `bars` | `Practice = +48% ai; Test = -17% alone`: name, value as it is written, colour | `size` of the labels; `max=100` to give two charts one scale |
| `trend` | `Mon = 3; Tue = 5; Wed = 9`: a line from left to right | `fill` is the line's colour; `size`; `max` |
| `chat` | `me: What's the answer?; ai: What have you tried?` | `fill` colours the `ai` messages; `size` |
| `arrow` | what it connects | `dir`: right, left, up, down, up-right, up-left, down-right, down-left, from one edge of the box to the other; `bend=25` curves it (minus: the other way); `stroke` |
| `figure` | a pose and a face: `point happy` | `face=left` turns it round; `stroke`, `fill` (the head) |

Poses: stand, walk, wave, point, think, cheer, shrug, hold, sit, slump. Faces: calm, happy, sad, worried, cross. A figure needs a box about 0.73 times as wide as it is high in pixels; put a `rect` under one that sits.

Charts and chats show everything from the start. To bring in one item on a word, give it a cue `add item=2`; it is hidden until then and its place is kept free. If it comes in a later beat, write `shown=1` where the layer first appears: only the first item is there, and `same` layers remember what has arrived.

In `text`, `*word*` sets a word in italics, in the colour of `accent=`.

**Footage.** `camera` layers need the edit flow's `prepare`. All four run on the film's clock, so one can replace another at any moment without a jump. They fill their box; `crop=20 5 60 60` (x y width height in % of the footage) uses only that part, so give box and crop the same proportion, otherwise the rest is cut off evenly. Layers listed before `person` show behind them. A `video` layer starts at the beginning of its file, or at `from=2.5` seconds. `build` reports layers that cover the face.

Styles: `fill`, `accent`, `stroke` (colour names), `size` (text height in % of the frame height: 8-14 for a hero number, 5-7 for a line, at least 2.4 for a label), `font` (`display` or `body`), `weight`, `align` (`left`, `center`, `right`), `radius`, `crop`, `from`.

Text must fit: a line holds about `box width in px / (size in px x 0.54)` characters.

## Cues

- `at`: `start`, `end`, `music 9.8s` (a moment of the music, which starts with the film), `"spoken words"` (when they begin) or `after "spoken words"` (when they are finished), each with an optional `+0.5s` or `-0.2s`. Words must be spoken in this beat; add `#2` for the second time they occur. Use the script's own words: "forty eight", not "48".
- `move`: a name from `scripts/motion.json` and optionally its length: `rise-in 0.6s`. `move-to 0.6s box=10 20 30 40` (a picture keeps its proportions and sits in the middle of its box, so for one that stands on the ground keep the box's proportions and its bottom edge), `color-to fill=ai` and `text-to text="New words"` need a value. `strike fill=alone` sets the colour of the line. A line in the colour of the words hides them: give the words `color-to fill=muted` at the same cue.
  - Enter: cut-in, fade-in, rise-in, drop-in, pop-in, slide-in-left, slide-in-right, lift-in, speak-in (each word rises when it is spoken; the words must be in the beat, in order), wipe-in, draw-in, type-in, words-in, grow-up, grow-down, grow-right, count-up
  - Change: move-to, color-to, text-to, dim, undim, strike, `highlight fill=alone` (a bar sweeps in behind the words), pulse, shake; `add item=2` (bars, trend, chat); `pose-to pose=cheer happy` and `walk-to 1.5s box=...` (figure); `view-to 0.8s box=...` with layer `frame` moves the camera, `box=0 0 100 100` shows everything again
  - Exit: cut-out, fade-out, slide-out-left, slide-out-right, drop-out, shrink-out, lift-out (text)
- A layer with an entrance is hidden until then. A layer without one is there when the beat starts. Everything still visible at the end leaves with the transition.
- `sound`: a file, with `vol=0.5` if it should not play at 0.35 and `fit` if it must last exactly as long as its move (a marker, a pencil), or `music: start`, `stop`, `duck`, `resume`, `swell`. For a sound without a move, put `-` in layer and move.

Transitions: cut, carry, crossfade, push-left, push-up, wipe-left, zoom-through, color-flood, dip. `carry` is a cut in which `same` layers stay exactly in place.

## Assets

File names: `sfx_`, `music_`, `img_`, `logo_`, `sticker_` or `video_`, then lower case words with `_`. `how` is `draw`, `sfx: how to make it`, `find: search words` or `user: what to look for`.
