# The storyboard of a clip

`make` has written settings, beats, words, footage and headline. You decide what is added. The form is that of every storyboard; `references/storyboard_quick.md` has every layer and move on one page: read it once. Settings that are already there: `look: line`, `captions-style: kinetic` (two to four large words that pop up as they are spoken), `captions-key` (words lifted in the accent colour: about one in eight, never all).

## The upright frame

In % of the height, for 1080x1920:

| Height | What stands there |
|---|---|
| 0-11 | nothing: the app's bar |
| 11.6-22 | headline, first 3 to 4 seconds, box no wider than `8 .. 78 ..` |
| 20-59 | the face, or a slide (`whole` and `part` stand at 20-59), or your drawing |
| 61-74 | captions |
| 77-100 | nothing: title and buttons. In the lower half also nothing right of 85 |

`make` prints where the face lies. Nothing goes over eyes or mouth. If the captions cover a mouth or a slide, move them for the whole clip with `captions-top: 66`, or `44` for a `stack`, where they stand on the seam; `make` sets this for a clip that is mostly stacked.

## What to add

Decide beat by beat, in this order, and stop as soon as the beat works:

1. **Nothing.** A strong line on a face needs only its captions.
2. **A move of the picture** on the word that matters: `cam | move-to 0.3s box=-6 -4 112 112` goes closer at once, `move-to 3s box=-4 -3 108 108` drifts; `box=0 0 100 100` goes back. Not on every beat, and no more than 112: the footage is enlarged already.
3. **A cutaway:** for 1.5 to 4 seconds a drawing takes the frame while the voice goes on. It shows the thing the words name, or its change: a head that fills, a pile that falls, a line that breaks off. This is where a clip stops being a crop. Two grounds: without the `cam` layer on the plain ground; or the speaker stays behind it at a third of the light, which looks richer and is the better choice for more than 2 seconds: keep `cam`, with the cue `| start | | cam | dim | - |` and the drawing in a layer below it in the table.
   Stand the drawing large, about `10 14 80 42`. After one cutaway the speaker comes back; never two in a row, or the clip loses its person. In a cutaway something has to change all the time: things are eaten, added, fall. A drawing that only stands there works for one second.
4. **One or two words or a number** beside the face, only if the captions do not say them: what "it" refers to, a name, the sum.
5. **The film as an object:** `cam | move-to 0.4s box=20 12 60 60` over a coloured ground makes room for a drawing under or beside it.

About a third of the clip may be cutaways. At least one, unless the footage itself changes all the time. Something changes every 2 to 4 seconds: a cut, a move, a drawing. While the speaker says the strongest line, nothing else moves.

- **Graphics already in the video** (slides, titles, animations): use them with `whole` or `part` if they can be read, and do not draw the same thing again. If the crop cuts one in half, hide it with a cutaway or go back to `ideas.md` and choose another view.
- **Never** repeat the captions in a text layer. Never invent a number, a name or a quote. No emoji rain, no arrows at nothing, no shaking for its own sake.
- **Drawings:** SVG, one style for all clips of the video: white lines 12 wide in a 640 x 700 drawing, one accent colour, no text inside. Parts that move separately are separate files of the same size, in the same box.
- **Sounds:** each has a visible cause; `vol=0.15` to `0.25`; at most one every two seconds. `make` puts three into `assets/`. Others: the sounds flow, or copy from another clip. No sound on the captions.
- **Music:** only a file from the user, with `music: name.mp3` and `music-level: 2%`.
- **The last beat** ends on the payoff. Let its last picture stand for the pause; add no "follow me" unless the user asks for it.

Beats: one per row; split one that lasts over 5 seconds where the voice pauses, by dividing its `voiceover` line. All `voiceover` lines together stay exactly the words of `spoken.md`. If the headline should stand longer than beat 1, take it over with `card | same | 1.card` and `headline | same | 1.headline`.

`done` says what a person can see in a still: "head full of yellow dots at 'overload', empty after 'goes away'".

## A finished cutaway

```markdown
## Beat 3: Too much

- transition_in: cut
- background: ground
- voiceover: "If you overload, the comprehension goes away."
- scene: A drawn head fills with dots, then all of them drop out
- focus: the dots inside the head
- done: at "overload" the head is full of yellow dots, after "goes away" it is empty

| layer | kind | content | box | style |
|---|---|---|---|---|
| dots | image | img_dots_inside.svg | 14 14 72 42 | |
| head | image | img_full_head.svg | 14 14 72 42 | |

| at | time | layer | move | sound |
|---|---|---|---|---|
| start | | dots | wipe-in 0.7s | sfx_tap.mp3 vol=0.2 |
| "goes away" | | dots | drop-out 0.45s | sfx_slide_away.mp3 vol=0.2 |
```

New files get a row under `## Assets`: `| img_full_head.svg | Head from the side in one white line | draw |`.

## Look at the pictures

`board` shows one moment of each beat. The very first frame of the clip counts most, as it is what a feed shows: if the eyes are closed there, let a drawing or a wider picture stand for the first 0.6 to 0.8 seconds, or change the first row in `ideas.md`. Check also: the headline does not cover the eyes; the drawing is understood in half a second without the voice; the beats before and after a cutaway differ in size or place; the clips of one video look like a family.
