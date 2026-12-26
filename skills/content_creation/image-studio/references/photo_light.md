# Light: from flat to a photo with a mood

Contents: [Principle](#principle) · [Guide the eye](#guide-the-eye) · [Backlit people](#backlit-people) · [Window or studio light](#window-or-studio-light) · [Golden hour](#golden-hour) · [High key](#high-key) · [Low key](#low-key) · [Neon and two colours](#neon-and-two-colours) · [Sky](#sky) · [Fake-looking light](#why-light-looks-fake)

## Principle

New light must agree with the light that is there. Before you add any, find the shadow under the nose or beside an object: that is where the light comes from. Strengthen this side and it looks real; light the other side and it looks odd, though few people could say why. Flat light from a grey sky has no side, so there you may choose.

Light has four properties: **side, size, colour, amount.** Large and near is soft and kind. Small and hard is dramatic. Warm comes forward, cool goes back.

## Guide the eye

The strongest edit in most photos is quiet: the subject up a third of a stop, the rest down half a stop.

```json
[
  {"op": "exposure", "ev": 0.3, "mask": {"subject": true, "feather": 0.01}},
  {"op": "exposure", "ev": -0.5, "mask": {"background": true, "feather": 0.02}},
  {"op": "color", "saturation": -15, "mask": "background"}
]
```

Without a subject model, two `radial` masks do nearly the same. Darken a bright corner with a negative `light` centred outside the frame: `{"op": "light", "at": [1.1, -0.1], "size": 0.5, "ev": -0.9}`.

## Backlit people

Decide first: is the person the story, or the shape against the light? For the person, bring the highlights down, then lift the subject by 0.4-1 stop, and leave them a bit darker than the background, as the eye expects. Then `{"op": "glow", "value": 12}` ties both together. For the shape, go the other way: blacks down, and let the face go.

Deep skin in good light also measures dark. Look for a bright rim around the person; without it, the person is not backlit and should stay as rich as they are.

## Window or studio light

`relight` shapes heads and bodies from one side. It works best on flat, frontal light.

```json
[
  {"op": "relight", "source": "left", "ev": 0.7, "height": 40, "shade": 65},
  {"op": "exposure", "ev": -0.4, "mask": "background"}
]
```

- **Rembrandt**: source 135-150, height 45, ev 0.9-1.1, darker background.
- **Soft beauty**: source top, height 70, ev 0.35, shade 30.
- **Film noir**: source left or right, height 15, ev 1.3, then `bw` with contrast.

It guesses the shape from the outline and the face. At 1.2 and more, check the nose and the neck at zoom. On a face that already has a strong side light, use `light` on that side instead.

## Golden hour

Real evening sun is low, warm and hazy, and the shadows turn cool. Colour alone is only an orange photo.

```json
[
  {"op": "light", "at": [0.95, 0.15], "size": 0.8, "ev": 0.7, "color": 3300, "haze": 25},
  {"op": "grade", "shadows": ["#2f4a63", 10], "highlights": ["#ffc983", 20]},
  {"op": "glow", "value": 14, "color": "orange"}
]
```

Put the sun on the side where it is, or just outside the frame. Needs some direction in the original; on a dull noon photo keep it small.

## High key

Light, airy and close to white, but skin and one dark accent such as eyes or hair keep their depth. Lift with `mids` and shadows, not with exposure, so white clothes do not burn. The `airy` look is a start. **Small dark things on bright water, snow or sky** (birds, a boat, a person far away) fade first, and the proof does not notice: zoom on them, and keep them dark with a `curve` in a small mask.

## Low key

Most of the frame is dark and one thing is lit. Lower exposure by a stop, then bring back light only where it matters. Keep some faint detail in the dark, so it reads as night and not as a mistake.

```json
[
  {"op": "exposure", "ev": -0.9},
  {"op": "light", "at": [0.5, 0.45], "size": 0.35, "ev": 1.2, "color": 4300},
  {"op": "tone", "blacks": -15}
]
```

## Neon and two colours

Two coloured lights from opposite sides, on a dark photo. Choose colours that lie apart, such as magenta and cyan, or orange and blue. Leave the middle of the face nearly neutral, or the person turns into a poster.

```json
[
  {"op": "exposure", "ev": -0.5},
  {"op": "light", "at": [0.0, 0.4], "size": 0.55, "ev": 0.9, "color": "#ff2fa0", "haze": 12},
  {"op": "light", "at": [1.0, 0.5], "size": 0.55, "ev": 0.9, "color": "#19c8ff", "haze": 12}
]
```

## Sky

A sky wants to be a little darker than it was photographed: exposure -0.2 to -0.6 on `{"sky": true}`, highlights down, then a bit of clarity for clouds. Look where it meets trees and roofs. If the ground is dark and the sky is now dark too, lift the ground, or it becomes a storm.

## Why light looks fake

- Its side disagrees with the shadows.
- The background got as bright as the subject.
- A white circle with a visible edge: make `size` larger and `ev` smaller.
- Everything is lit. Light needs a dark part next to it.
