# Make a new object

Save `objects/NAME.txt` (small letters, one word) next to the scene file, then use `object: NAME`. Most objects need 4 to 12 lines; a machine such as a bicycle about 40. Sizes are in centimetres: a mug is 9 high, a lamp 39. **x** right, **y** up, **z** back; the viewer is at **minus z**: put a dial, window or label at the front with a negative z, such as `at 0 13 -3`. The lowest point stands on the table by itself.

First name the 3 to 6 parts that make it recognisable. Build big parts first. Parts must overlap by 0.2 or more.

```
about: trophy, award, winner
main: gold
spin gold: 0 0, 5 0, 5 1, 1.5 3, 1 7, 3 9, 6 13, 7 20, 6.5 20, 5.5 13, 0 10; round .2
tube gold: 6.2 18 0 .5, 10 18 0 .5, 9.5 13 0 .5, 5 11.5 0 .5
tube gold: -6.2 18 0 .5, -10 18 0 .5, -9.5 13 0 .5, -5 11.5 0 .5
box wood: 12 4 12 at 0 -2 0; round .3
```

`about:` search words. `main:` the material that takes the scene colour.

| Shape | Numbers | Good for |
|---|---|---|
| `spin` | outline points `x y`, x from the middle outwards | cup, bottle, wheel, lamp, bowl, tower |
| `slab` | flat front outline `x y`; `thick 2` | gear, star, leaf, arrow, shield, flag |
| `tube` | points `x y z radius` | handle, wire, stem, leg, pipe |
| `ring` | `radius thickness`; `from 0 to 90` for a part, 0 is up, 90 right | wheel, hoop, mudguard, handle |
| `spokes` | `from-radius to-radius thickness count` | wheel, fan guard, sun |
| `box` | `width height depth` | screen, case, book, house, shelf |
| `ball` | `width height depth` | fruit, knob, head of a thing |
| `cut` + shape | same numbers, no material | holes, slots, hollow parts |

The outlines of `spin` go bottom to top; start and end at x 0. For a hollow cup, go up outside and down inside.

**Options**, after the numbers: `at x y z` (middle of a box or ball, zero point of the others), `turn x y z` (degrees; `turn 90 0 0` lays a spin along z, `turn 0 0 90` along x; `turn 0 0 -65` leans its top to the right, `turn 0 0 65` to the left; it turns around the point given with `at`), `round .3` (soft edges), `smooth` (curved outline), `color red` or `color #aabbcc` (fixed colour), `around 6` (copies in a circle), `row 4 3 0 0` (4 copies, step x y z), `join .4` (melts into the part before), `rough .3` (uneven, for rock or bark), `bend .02` (curved slab), `straight` (tube with corners).

**Materials:** clay, matte, plastic, gloss, rubber, metal, dark (dark metal), gold, copper, wood, paper, leather, fabric, leaf, soil, stone, terracotta, glass, water, coffee, screen (glows), light (glows), keys (keyboard).

Brass is `gold` with `color #c3a056`; a `color` keeps the shine of its material.

**A tripod:** three `tube wood` from one point outwards, such as `tube wood: 0 60 0 1.6, 22 0 -13 1.1`, `… -22 0 -13 …`, `… 0 0 26 …`, and a small `ball` as foot under each.

**Glow:** `glow: x y z power 1500` adds lamp light; `down` for a shade.

`ring` and `spokes` stand upright and face the viewer. A wheel with its middle at 30 high: `ring rubber: 30 2 at 0 30 0`, `spokes metal: 2 28 .3 16 at 0 30 0`, `ball metal: 5 5 8 at 0 30 0`. `assets/drawing/objects/bicycle.txt` shows two of them in a frame.

## Check

1. Preview it alone: `place: cutout`, `object: NAME`.
2. Would a stranger name it? If not, make its most typical part bigger, and add one detail.
3. Fix every "touches nothing" line.
4. Side view: add `turned 60`.

`turn` and `turned` differ: `turn x y z` in the object file tilts one part, `turned 30` in the scene turns the whole object around its upright axis. `around 6` repeats a part in a circle around that same axis, so put the part to the side first (`at 5 0 0`).
