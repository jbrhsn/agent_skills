# Corrections: from "something is wrong" to a sound photo

Contents: [Read the photo](#read-the-photo) · [Too dark or bright](#too-dark-or-too-bright) · [Flat](#flat) · [Burnt sky or clothes](#burnt-sky-or-clothes) · [Wrong colour](#wrong-colour) · [Haze](#haze) · [Noise and softness](#noise-and-softness) · [Tilt and leaning walls](#tilt-and-leaning-walls) · [Spots](#spots) · [What cannot be saved](#what-cannot-be-saved)

A correction is finished when you no longer notice the fault. Going on until you notice the correction is the usual mistake.

## Read the photo

Ask four things while you look, in this order, since each hides the next:

1. **Is the main thing bright enough**, compared with what is around it? The eye goes to the brightest, sharpest, most colourful spot. If that is not the subject, light is the first job.
2. **Is there a real dark and a real light?** `LIGHT` gives darkest, middle and brightest.
3. **What should be white or grey, and is it?** Shirts, walls, paper, clouds, eye whites, teeth.
4. **What distracts at the edges?** Bright corners, half a person, a sign. Cropping is often the best edit.

## Too dark or too bright

`exposure` moves everything, `tone` only a part. When the whole photo is dark, start with exposure. When only parts are, leave exposure alone.

```json
[
  {"op": "exposure", "ev": 0.6},
  {"op": "tone", "shadows": 30, "highlights": -20}
]
```

A night, a silhouette or a candle is supposed to be dark: judge by whether you can read what matters. Shadows above 50 often look like cheap HDR; put `blacks` at -10 to -25 after it, so that something stays black.

## Flat

First set the ends, then the middle: `whites` up until the brightest part is nearly white, `blacks` down until the darkest is nearly black, then a little `contrast`. If it still looks dull, the cause is the light, not the contrast: read `references/photo_light.md`.

```json
[
  {"op": "tone", "whites": 20, "blacks": -20, "contrast": 10},
  {"op": "clarity", "value": 12}
]
```

Clarity above 30 makes dirty skin and grey halos. Give it a mask without people.

## Burnt sky or clothes

`tone` with `highlights` from -20 to -60. In a raw file there is often one to two stops above white, and the `ENDS` line says how much. In a finished JPEG, white is empty: taking it down makes it grey, not detailed. Then leave it white, or tint it a little with a warm highlight grade.

## Wrong colour

Choose by what you know:

- **Something in it is neutral**: `{"op": "white_balance", "gray": [0.4, 0.7]}`, at a mid-bright spot, not a burnt one.
- **Nothing certain**: `auto` at 30-60, then judge the skin or the whites.
- **Two kinds of light**, such as a window and a lamp: correct for the subject, then treat the other area with a mask.
- **The cast is the mood**, as at sunset, in candlelight or neon: keep most of it. A neutral sunset is a grey afternoon.

## Haze

`dehaze` 15-40, best with a mask on the distance, since the foreground seldom needs it. It darkens and colours at the same time, so lift exposure a little and look at the sky for blotches. Haze gives depth and quiet, so ask whether it is the point of the photo.

## Noise and softness

`denoise` first in the list: `chroma` 50-70 is nearly free, `luma` over 50 is waxy. Fine grain is not a fault, and once the photo is on a phone nobody sees it. A bit of `grain` in `finish` even hides uneven noise. Real blur from shaking or missed focus cannot be undone; a smaller size, some grain or black and white make it look meant.

## Tilt and leaning walls

A sea horizon, a door or a tower has to be right; people feel half a degree. `look` straightens only when sure. Set `rotate` by a line you trust, and `vertical` 10-30 for buildings that fall backwards. Leave a little of the lean in a tall building, since fully upright looks top-heavy.

## Spots

`heal` with `[x, y, r]` a little larger than the spot repairs dust, a pimple or litter on calm ground. Find the place with `zoom --at x,y`. It copies from the surroundings, so it fails on lettering, patterns, faces and anything larger than about 3 % of the frame. Crop, darken or blur those.

## What cannot be saved

Say it plainly: missed focus on the eyes, strong motion blur, a face burnt to white, a person cut in half. Offer the best honest use: small, black and white, a tight crop, or another frame from the series.
