# Styles: use, bend and invent them

Contents: [Choose](#choose) · [Bend](#bend-a-ready-style) · [Invent](#invent-your-own) · [Match](#take-a-look-from-another-photo) · [Set](#one-look-over-a-set) · [Words into settings](#words-into-settings)

## Choose

Run `photo.py looks RECIPE` after the fixes, open the one picture and compare. Each look has `about`, `for` and `avoid` in `SKILL/assets/photo/looks/NAME.json`. Do not take the loudest: on its own beside others it wins, in a feed it tires. Ask which one makes you look at the subject.

By mood: **light** airy, pastel, clean. **Warm** golden, warm-film, earth, food. **Quiet** matte, soft-bw, cool-film. **Dark** moody, cinema, noir, neon. **Strong** vivid, slide, teal-orange. **True** clean, product. **Old** vintage.

## Bend a ready style

`strength` 0.5-0.8 is usually better than 1. Looks may be stacked at low strength. For anything more, copy the look's `steps` into `style` and change them. That is what they are for; a look used as it comes is a filter, and one fitted to the photo is an edit. A look's grain and vignette are in its own `finish`: copy them to the recipe's if you like them.

```json
[
  {"op": "look", "name": "matte", "strength": 0.6},
  {"op": "hsl", "green": [15, -35, -12]},
  {"op": "exposure", "ev": 0.2, "mask": "face"}
]
```

## Invent your own

Start from a sentence, not from sliders: "wet asphalt after rain, one yellow umbrella", "a postcard found in a drawer in 1974". Then answer four questions:

1. **Black and white points**: real black, or faded? pure white, or cream? (`curve`)
2. **Contrast**: hard, or soft with long middle greys? (`curve`, `tone`)
3. **Palette**: which two colours stay, which step back, where do they move? (`hsl`)
4. **Tint**: what do shadows and lights lean to? (`grade`) Then texture: glow, grain, softness.

```json
[
  {"op": "curve", "points": [[0, 0.05], [0.25, 0.2], [0.5, 0.5], [0.8, 0.82], [1, 0.95]], "channel": "rgb"},
  {"op": "hsl", "blue": [-15, -25, -10], "green": [20, -45, -10], "yellow": [-6, 10, 5]},
  {"op": "grade", "shadows": ["#26404a", 18], "highlights": ["#f3e2b8", 14]},
  {"op": "glow", "value": 12, "color": "orange"}
]
```

Test it on a photo with skin, one with sky and one that is dark. To keep it, write `{"about": "…", "for": "…", "avoid": "…", "steps": […], "finish": {…}}` as a `.json` in the user's project and call it by path: `{"op": "look", "name": "../../looks/rain.json"}`. The steps may contain masks and your own Python.

If the user names a photographer, film or era, translate what makes it recognisable into light, palette, contrast and crop. Do not promise a copy.

## Take a look from another photo

`{"op": "match", "to": "../../REFERENCE.jpg", "tone": 40, "color": 60}` takes tone and palette. It works when both photos have similar content and light. Look at the reference first and say what makes it work; often two `hsl` changes and a curve get closer than `match`.

## One look over a set

Finish the lead, the photo the set stands or falls with (`flows/photo.md` says how to choose it). Then:

```bash
PY SKILL/scripts/photo/photo.py apply RECIPE PHOTO PHOTO PHOTO
```

Every photo gets its own fixes and the same `style` and `finish`. Masks by name, such as face or sky, find their place again. Places in numbers, such as `radial` or `light` with `at`, are copied as they are, so check them. Look at the set as a whole: the same skin, the same black, the same warmth. Correct the odd one out with a small exposure or temperature change in its `fix`. A set is also about order: open with the strongest, vary near and far, end quietly.

## Words into settings

| The user says | Often means |
|---|---|
| professional | even light on the subject, calm background, true whites, exact crop |
| pop | brighter subject against darker surroundings, not more saturation |
| cinematic | darker, soft highlights, two colours, a wide crop, `cinema` |
| aesthetic, clean | fewer colours, bright, space |
| moody | darker surroundings, less green, one warm light |
| natural | corrections only, or `warm-film` at 0.4 |
| film | faded black, soft lights, tinted shadows, fine grain |
| like an iPhone or HDR | they mean bright shadows; keep some black |
| warmer | `temp` 8-15, or a warm highlight grade so that whites stay white |
