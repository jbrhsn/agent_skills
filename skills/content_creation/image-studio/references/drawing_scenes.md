# Scene recipes

Copy one, change the colours and the quiet side. Lines not written get a good default.

| Wanted | Lines |
|---|---|
| Calm title background | `light: dawn, misty` `back: hills` `middle: lake, calm` `quiet: top` |
| Success, summit | `light: sunset, from left, clear` `back: mountains, tall, near, snowy` `middle: meadow` |
| Drama, risk | `light: storm` `back: mountains, rocky` `middle: lake, wavy` |
| Travel, holiday | `light: day, clear` `middle: sea` `front: beach, palm trees, left, 3` `quiet: right` |
| Spring, health | `light: day` `sky: few clouds` `back: hills, green` `middle: meadow` `front: flowers` |
| Autumn, focus | `light: dawn, misty` `back: forest, autumn` `middle: lake, calm` `front: oak trees, right, 3` |
| Desert, patience | `light: sunset` `middle: dunes` `sky: clear`; the last light: `light: sunset, low, clear` |
| City, business | `light: night` `back: city` `middle: lake, calm` `quiet: top` |
| Monsoon, rain coming | `light: storm` `sky: heavy, rain, far` `back: hills, green, low` `middle: meadow` `quiet: top` |
| Night, sleep | `light: night` `sky: stars, moon` `back: hills, low` `middle: lake, calm` `quiet: right` |
| Winter | `light: overcast` `sky: snow` `back: mountains, snowy` `middle: lake, calm` `front: pine trees, right, 4` |
| Working late | `place: desk` `light: evening` `object: lamp, left` `object: laptop, center` `object: mug, right` `wall: slate` |
| Bright office | `place: desk` `light: day, from left` `object: monitor, center` `object: plant, right, big` `object: notebook, left` |
| Security | `place: desk` `light: studio` `object: server, left` `object: padlock, gold, big, right` `wall: charcoal` |
| Money, saving | `place: studio` `object: coins` `object: plant, small` |
| Idea | `place: studio` `light: evening` `object: bulb` `wall: navy` |
| Reading, rain at the window | `place: desk` `light: storm` `sky: heavy, rain` `back: hills, green` `wall: cream, window` `object: books, left` `object: mug, center` `object: candle, cream, right, small` `camera: wide` |
| Working at night | `place: desk` `light: night` `back: city` `wall: navy, window` `object: lamp, left` `object: books, center` |
| Desk in the open air | `place: desk` `light: sunset` `back: mountains` `middle: lake` `object: mug, left` |
| Tech backdrop | `pattern: grid` `colors: midnight, cyan, violet` |
| Warm backdrop | `pattern: spots` `colors: navy, amber, orange` `quiet: left` |
| Clean backdrop | `pattern: soft` or `waves`, `colors: navy, blue, teal` |

## Sizes

- Slide or video 1920x1080. Article 1600x900. Square post 1080x1080. Phone 1080x1920. Object 1200x1200.
- Bigger is slower. More than 4 million pixels only when the user asks.

## Text on top

- Write `quiet:` for the side with the text. `quiet: top` moves the horizon down.
- Keep the subject on the other side: `quiet: right` goes with objects or trees at the left.
- Put the text on in the slide or video tool, not here.

## A set that belongs together

Keep `light`, `wall`, `table`, `look` and the colours the same in every scene file. Change only the objects or the `seed`.

## Colours

Simple names work: navy, teal, sage, cream, terracotta, amber, charcoal, slate and more, also "dark green" or "light blue". For brand colours use `#hex`. If a `brand/` folder exists, take the colours from it.
