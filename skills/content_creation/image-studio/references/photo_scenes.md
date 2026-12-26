# Scenes: what matters in each kind of photo

Contents: [Landscape](#landscape) · [City and architecture](#city-and-architecture) · [Street](#street) · [Night](#night) · [Food](#food) · [Product](#product) · [Interior](#interior) · [Animals](#animals) · [Events and sport](#events-and-sport) · [Travel](#travel) · [Flat lay and details](#flat-lay-and-details)

Each part says what makes the photo work, a start, and the cliché to avoid.

## Landscape

Depth: foreground, middle, distance, each a little different in brightness and colour. The distance is lighter, cooler and softer, so do not remove all of the haze.

```json
[
  {"op": "tone", "highlights": -35, "shadows": 20, "blacks": -15},
  {"op": "exposure", "ev": -0.3, "mask": {"sky": true}},
  {"op": "light", "at": [0.6, 0.6], "size": 0.4, "ev": 0.4, "color": 4500},
  {"op": "clarity", "value": 18, "mask": {"not": {"sky": true}}}
]
```

Avoid: every leaf sharp, a purple sky, neon grass. Looks: `slide`, `earth`, `cinema`, `moody` in rain.

## City and architecture

Lines first: `rotate` and `vertical`. Then quiet colour and one accent. Cool concrete with warm windows works at dusk. Clarity 20-30 suits stone. Avoid tilting for drama without a reason.

## Street

Moment before beauty. Keep shadows deep, let the light patch lead to the person, crop away the second story. `cool-film`, `matte`, `noir`. Grain fits. Do not retouch strangers.

## Night

Black should stay black. `denoise` chroma 70, highlights -40 for signs and lamps, a small `glow` around lights. Lift only the subject. Cool shadows against warm lamps give depth. If everything is orange from street lights, `white_balance` auto 40-60, then `hsl` orange down.

## Food

It must look warm, fresh and close. White plates white, a slightly warm middle, juicy highlights. Greens fresh, never yellow; reds deep.

```json
[
  {"op": "white_balance", "auto": 50},
  {"op": "exposure", "ev": 0.25},
  {"op": "look", "name": "food", "strength": 0.8},
  {"op": "texture", "value": 15, "mask": {"radial": [0.5, 0.55, 0.3]}}
]
```

Light from behind or the side makes it shine, so strengthen that side. Avoid blue shadows and heavy vignettes. Drinks may be darker and moodier.

## Product

True colour and shape, clean edges, much quiet space. Set `gray` on something neutral. For shops use `backdrop` white or light grey with `shadow` 30-45, square, `crop` with `zoom` near 1. For social, keep a real surface and darken around it. Never change the product's colour. If the product fills the frame or is made of glass, look at the mask first; parts that are out of focus turn see-through on a new backdrop, so there darken the real background instead.

```json
[
  {"op": "backdrop", "color": "#f7f6f3", "to": "#e4e1da", "shadow": 35},
  {"op": "look", "name": "product", "strength": 0.7}
]
```

## Interior

Upright walls, bright and even, windows with something in them. Lamps may stay warm while daylight is neutral: pull down orange with a colour mask, not the whole photo. Looks: `airy`, `clean`, `earth`.

## Animals

Treat the eyes like a person's: sharp and lit, with a radial mask, since the face finder knows only people. `texture` 20 on the fur with the subject mask. Black fur needs lifted shadows, white fur lowered highlights.

An animal stands on the ground, so `bokeh` always needs `ground` at its paws, such as `[0.55, 0.9]`: else the ground and thin legs blur away with the background. Zoom to the paws, the tail and the leash. To remove a leash or a rope, `heal` in many small circles or a step of your own (`references/photo_custom.md`); say so if a trace is left.

## Events and sport

Coloured stage light is the atmosphere: do not neutralise it. If skin is purely red or blue, use black and white. A tighter crop makes sport faster. One recipe for the series, then small changes: `references/photo_styles.md` shows how.

## Travel

The place should be recognisable and inviting. Choose the one colour of the place and let it lead: blue doors, yellow walls, red sand. `warm-film`, `vivid` at 0.5, `slide`. Small people give size, so keep them visible with a little light.

## Flat lay and details

Square to the edges, even light, two or three colours. Straighten with `rotate`, `vertical` and `horizontal`. A gentle shadow side keeps it from looking like a scan.
