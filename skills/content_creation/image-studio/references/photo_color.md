# Colour and skin

Contents: [Plan](#plan-few-colours) · [Which tool](#which-tool) · [Skin](#skin) · [Deep skin](#deep-skin) · [Grading](#grading) · [Black and white](#black-and-white) · [Typical faults](#typical-faults)

## Plan: few colours

Photos that stop people while scrolling usually have two or three colours. Before you add colour, find the one that fights with the subject and calm it. A red bin behind a portrait, green light from a tree on a face or a blue screen matters more than any grade.

## Which tool

| You want | Use |
|---|---|
| all of it a little richer | `color` with `vibrance` 10-25 |
| one colour calmer, darker or moved | `hsl` |
| a mood in the shadows and lights | `grade` |
| film colour | `curve` with `channel: "rgb"`, or a look |
| the colour of another photo | `match` |
| the user's own preset | `lut` |

Greens from phones are often too yellow and loud. This makes them calm and expensive-looking:

```json
[{"op": "hsl", "green": [12, -30, -10], "yellow": [-8, -20, 0]}]
```

A deeper blue without a plastic sky: `"blue": [-4, 5, -18]`, so darker, hardly more colourful.

## Skin

Skin of every tone lies in a narrow range of orange. In good colour it is neither pink nor yellow, and shadows on it stay warm. Check cheeks, not the nose or ears, which are redder.

- Too red: `"red": [10, -12, 4]`. Too yellow or green: `"orange": [-8, -5, 0]`.
- After a strong grade put `{"not": "skin"}` in the mask, or run the grade at a lower `amount`.
- Whites next to skin, such as eyes, teeth and a shirt, tell you more than the skin itself.

## Deep skin

Deep skin is beautiful with rich shadows and clear highlights. The usual faults are lifting it until it turns grey, and teal in its shadows. So: do not brighten a person because a number is low, keep `protect_skin` at 70 or higher, use a warm light rather than more exposure, and let the shine on cheek and forehead live, since it gives shape (`shine` in `portrait` 0-15). Separate a dark subject from a dark background by lighting the background or a rim, not the skin.

## Grading

Shadows one way, highlights another, and the difference makes depth. Cool shadows with warm highlights fit nearly everything; the other way round looks strange and can be just right for fashion.

```json
[{"op": "grade", "shadows": ["#1f4a55", 22], "highlights": ["#f6cf9a", 16], "balance": -10}]
```

Strength 10-25 is a mood, 40 is an effect. Take the colours from the photo itself: a tint that already exists somewhere in the frame nearly always fits.

## Black and white

Choose it when light, shape or expression carries the photo, or when colours only disturb. Not as a rescue for a dull photo. `bw` mixes the greys: orange up for bright skin, blue down for a dramatic sky, green up for leaves. Then real contrast: one part truly black, one truly white.

```json
[
  {"op": "bw", "orange": 20, "red": 5, "blue": -40, "green": 10},
  {"op": "tone", "contrast": 20, "blacks": -18, "whites": 12}
]
```

## Typical faults

- **Everything colourful.** Lower saturation, then bring back the one colour that matters with a colour mask.
- **Orange people, teal walls.** Halve the grade.
- **Dirty whites.** Mask the grade with `{"not": {"light": [0.85, 1]}}`.
- **Colours that break into patches** in a sky: less saturation, no more dehaze, some grain.
