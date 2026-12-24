# Concepts, layouts and sizes

## Finding a concept

The title says one half, the picture the other. Title "3 Apps I'm Building": the picture asks what they are for. Good sources, in this order:

1. **The moment before or after it goes wrong,** with one clue: two totals that differ, a month that is empty on day 1.
2. **The one object of the video,** larger than life, with something not right about it.
3. **A face that reacts** to the object beside it. A face alone says little unless people know it.
4. **A before and after,** split down the middle.
5. **A number** that surprises, only if the video shows it.

Weak: the video's title as text, a logo, a screenshot at full size, five small things, a stock picture.

## Layouts (landscape, box in % of the frame)

| Layout | Person | Words | Object |
|---|---|---|---|
| **Face and cards** | right, `46 5 74 96` | `4 10 52 18`, size 14 | up to three cards in one row, each about `18 x 40`, from y 36 |
| **Face and number** | right, `46 5 74 96` | two lines, size 20-24, left half | the number is the object |
| **Face and object** | right, `46 5 74 96` | `4 9 60 18`, size 14 | left, `3 33 47 60` |
| **Object alone** (faceless) | none | one line at the top or left, size 14-20 | in the middle or right, 50-70% of the height |
| **Before and after** | none, or small in the middle | one word on each side, size 12-16 | the same thing twice, a line between |

Mirror them to put the person on the left. For a Short (`--frame vertical`): words at y 10-25, face or object at y 30-75, nothing important below 78.

- **A person's box** comes from `cut`; the ones in this table are an example for one person. A box may reach beyond the frame. Put the middle of the face at 70-80% of the width. y + height is 100 or more. The head may come close to the top edge but not touch it.
- **Room for the shoulders:** they are much wider than the head. Low words end before about x 52, high ones may go to x 60.
- **Width of words:** about `0.34 x letters x size` % of the width for a heavy sans serif. "3 problems" (10) in size 14 needs 48. If it does not fit it breaks into a second line, and `make` reports that the words need more room.
- **Words:** `weight=900`, `align=left` beside a person. White, or one signal colour for the one word that matters. No thin letters, no full sentence.
- **Running time:** the corner from x 85, y 85 is covered by YouTube. Clothes may be there, words and faces not.
- **Order in the table is back to front:** ground, object, person, words. An object partly behind a shoulder gives depth.

## Colour

The ground takes the film's darkest or lightest colour; the person and one accent stand out from it. Clothes count as a colour: orange on navy needs no second accent beside it. Red (`#FF5A4F` on dark) for what is wrong, green for what is right, nothing else. YouTube's page is white or nearly black, so a ground of exactly these colours loses its edge.

The film's colours were chosen for large areas; as letters they can be too faint. Then darken or lighten that same colour until `make` accepts it, and add it to the settings under its own name (`color-ai-dark`). White and black are always allowed.

## Drawing icons

A viewBox of about 400 x 440 for a card, lines 14-20 wide with round ends, at most two things in it. White lines, one part in the signal colour. At 168 px wide a whole card is 30 px: if you cannot name it in the preview, draw something simpler.

The film's `look` works here too: `paper` gives every picture a torn white edge and a shadow, so draw without your own outline glow, and leave more room between things. A picture that stands on the ground or hangs from a line needs its number or name on the same side of that line.

Keep objects out of the corner under the running time as well, if they are needed to understand the picture.

## A whole concept

`start` has written the settings. Add this above `## Assets`, one beat for each concept, numbered 1, 2, 3. The cue table stays empty; `hold: 1s`, `voiceover: none` and the three description lines are always needed.

````markdown
## Beat 1: The wrong number

- transition_in: cut
- background: ground
- voiceover: none
- hold: 1s
- scene: Two totals that should be the same, one of them red; the presenter stands beside them
- focus: the two numbers
- done: both numbers fill the left half, a red not-equal sign between them

| layer | kind | content | box | style |
|---|---|---|---|---|
| room | image | img_backdrop.png | 0 0 100 100 |  |
| me | image | img_me_calm.png | 46 5 74 96 |  |
| one | text | 50,000 | 4 7 50 27 | size=22; fill=ink; font=display; weight=900 |
| neq | text | ≠ | 4 34 50 28 | size=22; fill=alarm; font=display; weight=900 |
| two | text | 48,750 | 4 62 50 27 | size=22; fill=alarm; font=display; weight=900 |

| at | time | layer | move | sound |
|---|---|---|---|---|
````

`fill=alarm` needs `color-alarm: "#FF5A4F"` in the settings. Every picture needs a row under `## Assets`, for example `| img_me_calm.png | the presenter, serious | draw |`. All kinds of layers and styles are in the storyboard flow's `references/storyboard_format.md`; only its still parts matter here.
