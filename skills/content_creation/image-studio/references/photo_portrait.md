# Portraits

Contents: [Goal](#goal) · [A usual order](#a-usual-order) · [Retouch](#retouch) · [Eyes](#eyes) · [Hair and clothes](#hair-and-clothes) · [Background](#background) · [Crop](#crop) · [Kinds](#kinds-of-portraits) · [How it goes wrong](#how-it-goes-wrong)

## Goal

The person should like the photo and never think of retouching. Temporary things may go: a pimple, a crumb, tired rings. What belongs to them stays: moles, scars, freckles, lines, the shape of the face. If the user asks for more, stay inside that.

## A usual order

```json
[
  {"op": "heal", "auto": 50},
  {"op": "portrait"},
  {"op": "exposure", "ev": 0.2, "mask": {"face": true, "feather": 0.03}},
  {"op": "exposure", "ev": -0.4, "mask": {"background": true, "feather": 0.015}},
  {"op": "look", "name": "warm-film", "strength": 0.6}
]
```

Often three of these are enough. If the light on the face is dull, `references/photo_light.md` helps more than any retouch.

## Retouch

`portrait` is scaled to the size of the face, and its defaults suit most adults. Lower `smooth` to 10-20 for men with character, older people and documentary photos, and to 0 for children. Up to 45 for beauty and fashion. Raise `even` before `smooth`: patchy colour disturbs more than texture. **Judge first at the size of a phone, then at zoom.** People who edit zoomed in go too far.

`heal` with `auto` finds red blemishes and keeps moles and freckles. Look at the result: it can miss one, which you add by hand in `spots`, or touch make-up and face paint, where it does not belong.

## Eyes

They carry the photo. A small lift with `{"op": "exposure", "ev": 0.25, "mask": "eyes"}` is enough. White eyeballs without veins look dead. If the eyes are in shadow, open the whole eye area with a soft radial mask, not just the eyes.

## Hair and clothes

`{"op": "texture", "value": 20, "mask": {"subject": true, "not": "skin"}}` gives hair and cloth bite while the skin stays soft. A loud shirt: lower that one colour with `hsl` or a colour mask.

## Background

In order of how natural it looks: darker, then calmer in colour, then blurred, then replaced.

- `bokeh` 0.006-0.012. For a standing person set `ground`, so that the floor blurs with distance. Strong blur on a photo where everything was sharp looks like phone portrait mode. Zoom to the hair edge.
- `backdrop` for headshots: a colour taken from the photo, with a gradient, looks more real than pure white. Hair against a bright, busy background may keep a rim; choose a backdrop close to the old brightness.

## Crop

Eyes on the upper third, some room in the direction of the look. Cut between joints, never at the neck, elbow, wrist or knee. A tight crop through the top of the hair is fine and strong; a tiny gap above it is not. For formats see `references/photo_export.md`.

## Kinds of portraits

- **LinkedIn or business**: `clean` 0.6, little retouch, calm background, friendly brightness. It must look like the person who comes in.
- **Editorial**: harder light, `matte` or `cool-film`, more shadow, less retouch.
- **Couple or family**: warm, soft, all faces equally bright. Check each with `zoom --face 0`, `--face 1` and so on.
- **Children**: light and natural colour, no skin work.
- **Selfie**: heal, soften the shine, darken the background; a phone has often sharpened too much, so `texture` -15 on skin.
- **Group**: judge the worst-lit face, not the average.

## How it goes wrong

| You see | Cause and way out |
|---|---|
| plastic | `smooth` or `denoise` too high; add some `grain` |
| grey or chalky skin | shadows lifted too far; use mids or a warm light |
| glowing eyes or teeth | halve them; teeth are never whiter than eye whites |
| a cut-out person | the background is too dark or blurred; halve it, add `glow` 8 |
| orange face | the look's warmth on warm light; lower `strength`, or orange saturation |
