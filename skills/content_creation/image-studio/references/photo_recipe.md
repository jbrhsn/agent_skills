# Recipes, masks and versions

Contents: [How a recipe runs](#how-a-recipe-runs) · [Order](#order) · [Masks](#masks) · [Versions](#versions) · [Save tokens](#save-tokens) · [Messages](#messages)

## How a recipe runs

The photo is opened as light, not as pixels: 32-bit, linear, with everything a raw file holds above white. Steps run from top to bottom, `geometry` first, then `fix`, `style`, the crop and `finish`. Because the photo itself is never changed, every setting can be undone by editing one line.

- **Places** are fractions of the whole frame after `geometry`: `[0, 0]` is top left, `[1, 1]` bottom right. The grid on `_work/look.jpg` shows them; after you change `geometry` much, read them off a proof.
- **Sizes** such as `radius` are fractions of the long edge, so a proof and a full-size export look alike.
- **Every step** also takes `mask` (where), `amount` (0-1, how much of it), `off: true` (skip it) and `why` (for whoever opens the recipe next).
- **File paths** in a recipe are seen from the recipe's folder.
- `geometry`: `rotate` (degrees, plus is clockwise), `vertical` (plus straightens buildings that fall backwards), `horizontal`, `turn` (90, 180, 270), `flip`. It zooms in by itself until no empty corner shows.

## Order

This order avoids most trouble, because each step works on what the one before cleaned up:

1. denoise, defringe, heal
2. white balance, exposure, tone, dehaze
3. local light: face, sky, background
4. portrait, bokeh or backdrop
5. the look or grade
6. clarity, texture, glow
7. `finish`: vignette, grain, border

Break it for effect: a grade before `bw` changes the greys, and `glow` before the grade gets coloured with it.

## Masks

A mask is a name or an object. Several keys in one object narrow it down.

```json
[
  {"op": "exposure", "ev": 0.3, "mask": "face"},
  {"op": "tone", "highlights": -40, "mask": {"sky": true}},
  {"op": "exposure", "ev": -0.6, "mask": {"background": true, "feather": 0.02}},
  {"op": "color", "saturation": -30, "mask": {"color": "green", "range": 45}},
  {"op": "exposure", "ev": 0.4, "mask": {"radial": [0.5, 0.45, 0.35]}},
  {"op": "exposure", "ev": -0.5, "mask": {"linear": [0.5, 0.4, 0.5, 0.0]}},
  {"op": "clarity", "value": 25, "mask": {"subject": true, "not": "skin"}},
  {"op": "white_balance", "temp": 12, "mask": {"light": [0.6, 1.0]}}
]
```

- `linear` is a graduated filter: nothing at the first point, full at the second. `radial` is a soft lamp.
- **See a mask before you trust it**: `photo.py mask RECIPE '{"sky": true}'` paints it red. Always do this for sky and subject when the change is strong.
- **Hide the edge.** A masked change of up to about half a stop is invisible on a decent edge. Beyond one stop, zoom in on the border. Halos come from too much change, seldom from the mask alone.
- **Subject** needs the extra model (`setup.py --subject`). Without it the mask is rough, and a `CHECK` line says so. Glass, thin straps and wild hair are its weak spots.
- **Sky** follows brightness and colour from the top of the frame. In thick haze it can run into far hills: narrow it with a linear mask, `{"sky": true, "linear": [0.5, 0.45, 0.5, 0.3]}`.
- `any` joins masks, `not` cuts one out, `invert` turns the result round.

## Versions

`look` never overwrites a recipe. For a second direction, copy the recipe to a new name in the same folder, or run `look PHOTO --name NAME`. Compare with `photo.py compare RECIPE_A RECIPE_B`. Exports carry the recipe's name.

## Save tokens

One proof shows more than ten measurements, and each picture you open costs about as much as a page of text. So: change several things you are sure about, then render once. Use `looks RECIPE warm-film matte moody` for three styles in one picture in place of three proofs. Zoom only when something may be wrong at full size.

## Messages

- `LOOK AT` open this picture now.
- `CHECK` something measured looks harmful, with the way out. It is a question, not an order.
- `STOP:` the command did nothing. The line says what to change.
- `KEPT` a recipe existed and stays as it is.
