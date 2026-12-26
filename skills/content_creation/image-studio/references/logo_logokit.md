# The kit: concept files

A concept is a short Python file. x goes to the right, **y goes down**. Draw on 0 to 1000; the size does not matter, because the script scales everything. Angles are degrees, clockwise, 0 points right (so 270 is up).

```python
from logokit import *

concept("Moonrise", "negative-space", "The moon rises out of an open book: the pages are cut out of the disc.")
palette(ink="#1B2A49", accent="#DD9F2E", dark="#131E36", light="#F6F1E4")

moon = circle(500, 470, 330)
page = path("M500 640 C430 560 300 540 130 570 L130 800 C300 770 430 790 500 860 Z")
book = page + page.mirror(x=500)                      # the other half is never drawn twice
mark((moon - book.grow(26), "accent"), book - rect(488, 600, 24, 300))

word("Nila", font="Young Serif", tracking=-5)
lockup("horizontal", scale=1.75, gap=0.42)
avatar(bg="ink", scale=0.68)
```

`concept(name, kind, idea)` is needed, and `mark()` or `word()` or both. The kinds are in `references/logo_thinking.md`. The third text is the idea in one sentence; it is printed in `brand.md`.

## Shapes

| Shape | |
|---|---|
| `circle(cx, cy, r)` `ellipse(cx, cy, rx, ry)` | |
| `rect(x, y, w, h, r=0)` | `r` one radius or four, from the top left clockwise |
| `squircle(cx, cy, size, n=5)` | soft square |
| `poly([(x, y), ...], r=0)` | closed polygon, corners rounded by `r` or a list of radii |
| `ngon(cx, cy, radius, n, turn=0, r=0)` `star(cx, cy, outer, inner, n=5, turn=0, r=0)` | first corner at the top |
| `ring(cx, cy, r, width)` | `r` is the outer edge |
| `arc(cx, cy, r, start, end, width, cap="round")` | part of a ring, `r` is the middle of the line |
| `wedge(cx, cy, r, start, end)` | slice of a circle |
| `line([(x, y), ...], width, cap="round", join="round")` | straight pieces; `cap` round, butt, square; `join` round, miter, bevel |
| `curve([(x, y), ...], width)` | smooth line through the points; without `width` a filled form, `closed=True` for a closed line |
| `path("M0 0 C...Z")` | SVG path data, filled |
| `glyph("N", font=, weight=, height=700)` | a letter as a shape, top left at 0,0 |
| `text("Two\nlines", font=, size=1000, leading=1.0, align="left")` | words as one shape, first baseline at y=0 |
| `letters("nila", font=, tracking=, kern={1: -20})` | the same as a list, one shape per letter, to change one of them |
| `text_on_circle("NAME", cx, cy, r, font=, size=, tracking=60, side="top")` | for emblems; the feet stand on `r`. `side="bottom"` uses the same ring below |
| `load("source/x.svg")` | list of (shape, colour) from an SVG |

## Combining and changing

`a + b` joins, `a - b` cuts, `a & b` keeps the overlap, `a ^ b` leaves the overlap out. `union([...])` joins a list. Every call gives a new shape; the old one stays.

| | |
|---|---|
| `.move(dx, dy)` `.rotate(deg, about=(x, y))` `.scale(k, about=(x, y))` `.skew(deg)` | without `about` around its own middle |
| `.mirror(x=500)` or `.mirror(y=500)` | the reflection; add it to the original |
| `.repeat(6, about=(500, 500))` | copies around a point; `sweep=180` for half a turn |
| `.grow(20)` `.grow(-20)` | wider or thinner all round |
| `.outline(20)` | only the contour, inside |
| `.round(20, inner=10)` | rounds all corners; parts thinner than twice the radius vanish |
| `.fit(x, y, w, h)` | into a box |
| `.bounds` `.w` `.h` `.center` | to place things exactly; `math` is there too |

**The most useful line:** `under - over.grow(26)` cuts an even gap around the shape in front. So two parts stay apart in one colour, and look as if one lies over the other.

## Letters and fonts

`font`, `weight` (100 to 900), `tracking` and `kern` in thousandths of the size. Variable fonts have more, as the font list says: `width=80`, `opsz=18`, `SOFT=100`, `WONK=1`. `features={"liga": False}` turns ligatures off. For an i without its dot write `ı`, for a j `ȷ`, and put your own dot on it:

```python
n, i, l, a = letters("nıla", font="Fraunces", weight=560, tracking=-8, SOFT=100)
moon = circle(i.center[0], i.bounds[1] - 175, 98) - circle(i.center[0] + 52, i.bounds[1] - 205, 84)
word(n, i, l, a, (moon, "accent"))
icon(i, (moon, "accent"))
```

## The parts of the logo

A layer is a shape (colour `ink`) or `(shape, "accent")`. Colours are `ink`, `accent`, `accent2`, `paper` (the ground, use it rarely; cut instead), or `"#RRGGBB"`.

| | |
|---|---|
| `mark(layer, layer, ...)` | from back to front |
| `word("Name", font=, weight=, tracking=, color="ink")` or `word(layer, ...)` | own shapes stand on y=0, or on `base=` |
| `tagline("Few words", font=, weight=, tracking=120, size=0.3)` | `size` as a share of the word's height |
| `icon(layer, ...)` | a simpler form for profile picture and favicon. Needed for wide wordmarks and for emblems |
| `palette(ink=, accent=, accent2=, paper=, dark=, light=, accent_dark=, accent2_dark=)` | `dark` is the dark ground, `light` replaces `ink` there. A gradient is `"#A1B2C3>#D4E5F6@90"` |
| `mono(gap=14)` or `mono(shape, ...)` | the one-colour version, if layers of different colours touch. `icon=shape` does the same for `icon()` |
| `on_dark(mark=[...], icon=[...], white=shape, icon_white=shape)` | other drawings for dark ground, for faces and everything that must not be turned round |
| `lockup("horizontal", scale=1.9, gap=0.55, stack_scale=3.2, stack_gap=0.9)` | first the leading form: `horizontal`, `stacked`, `mark` or `word`. Sizes in heights of the word |
| `avatar(bg="ink", scale=0.7)` | ground of the profile picture, and how far the mark reaches in it |

## Techniques in the examples

| Wanted | File in `assets/logo/examples/` |
|---|---|
| a form cut out of another; mirror | `01_moonrise.py` |
| a letter built from a frame and a stream | `02_river.py` |
| one changed letter | `03_crescent.py` |
| a seal with text on a circle, and its simple icon | `04_seal.py` |
| stripes that change by a rule | `05_reflection.py` |
| two letters with one stem | `06_nb.py` |
| one line width, drawn half and mirrored | `07_one_line.py` |
| a character, with eyes that stay white on dark | `08_owl.py` |
