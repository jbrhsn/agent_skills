# Toolkit tags

Contents: [Page](#page) · [Icons](#icons) · [Charts](#charts) · [Arrows](#arrows) · [Scale and fit](#scale-and-fit) · [SVG helpers](#svg-helpers) · [Restyling](#restyling) · [Commands](#commands) · [Faults](#faults)

Everything here is optional. The tags become plain SVG when the page is built. Mix them with your own HTML, CSS, SVG and inline scripts. Seeing nothing when you open the source file directly is normal: run `cs.py make` and open the result.

## Page

```html
<html lang="en" data-size="share">        <!-- share, a4, a4-wide, or WxH -->
<main id="sheet">
  <section class="page" id="p1"> ... </section>     <!-- one for each page, 1 to 4 -->
</main>
```

Already set: border-box sizing, no default margins, each `.page` is `position: relative` with the page size and cuts off its edges. Fonts named in `font-family` are embedded for you. Local images (`<img src="photo.jpg">`) are embedded too.

## Icons

```html
<i data-icon="drop"></i>                         line, 1em, takes the text colour
<i data-icon="drop" data-look="fill"></i>        solid
<i data-icon="drop" data-look="duotone"></i>     line with a pale fill
<svg ...><use data-icon="drop" x="40" y="20" width="60" height="60" fill="#24439b"/></svg>
```

Size with `font-size`, colour with `color`. Find names with `cs.py icons WORD…`. Use one look per piece. An icon is a label; for the main object, draw something bigger and better.

## Charts

`data-values` holds the items, split with `|`. A `*` after an item highlights it and quiets the others. A chart fills the width of its element.

```html
<div data-chart="bar"      data-values="Shower 46 | Toilet 31* | Taps 17" data-unit="%"></div>
<div data-chart="column"   data-values="Mon 12 | Tue 30*" data-prefix="₹" style="height:300px"></div>
<div data-chart="line"     data-values="India: 3 5 7 12* | Goa: 6 6 6 10" data-labels="2010 2015 2020 2025" style="height:300px"></div>
<div data-chart="area"     data-values="3 9 4 12" data-labels="Q1 Q2 Q3 Q4" data-guides="5 10" style="height:300px"></div>
<div data-chart="slope"    data-values="Rice 20 55* | Wheat 40 42" data-labels="1990 2020" style="height:340px"></div>
<div data-chart="dumbbell" data-values="Doctors 20 45 | Judges 5 14" data-labels="2000 2025" data-unit="%"></div>
<div data-chart="stack"    data-values="Sleep 8 | Work 9* | Rest 7" data-unit="h"></div>
<div data-chart="stack"    data-values="Asia: 30 40 30 | Europe: 60 20 20" data-labels="Young | Middle | Old" data-share></div>
<div data-chart="donut"    data-values="Coal 50* | Solar 30 | Wind 20" data-unit="%" data-center="50%|coal" style="height:340px"></div>
<div data-chart="waffle"   data-values="Yes 37* | No 63" data-cols="20"></div>
<div data-chart="icons"    data-values="7.5/10" data-icon="person"></div>
<div data-chart="icons"    data-values="Cars 42 | Bikes 25*" data-icon="car" data-per="5"></div>
<div data-chart="bubbles"  data-values="Earth 1 | Jupiter 11*" style="height:220px"></div>
<div data-chart="flow"     data-values="Coal > Power 40 | Power > Homes 25 | Power > Waste 15" style="height:340px"></div>
```

Give a height in CSS for column, line, area, slope, donut and flow. The others work it out.

| Option | On | Does |
|---|---|---|
| `data-unit="%"`, `data-prefix="₹"` | all | text after or before the number |
| `data-decimals="1"`, `data-compact`, `data-locale="en-IN"` | all | number format: 1.0, 1.2M, 12,34,567 |
| `data-max`, `data-min` | bar, column, line, dumbbell | fix the scale, for example to match two charts. `data-min` is refused where zero is needed. |
| `data-thick="40"`, `data-round="8"` | bars; round also waffle | bar thickness and corner, in px |
| `data-place="above"` | bar | labels above the bars, so the bars can use the full width |
| `data-only="hi"` | column | write only the highlighted value |
| `data-smooth`, `data-start` | line, area | curved line that never overshoots; also write the first value |
| `data-guides="5 10"` | line, area | reference lines at these values |
| `data-share` | stack with rows | each row fills 100% |
| `data-center="50%\|coal"`, `data-hole=".6"`, `data-from="90"` | donut | words in the middle, hole size 0 to .9, start angle |
| `data-cols`, `data-cells`, `data-gap` | waffle, icons | shape of the grid |
| `data-icon`, `data-look` | waffle, icons | use an icon as the unit |
| `data-per="5"` | icons with rows | one icon stands for 5. Say this on the page. |

Labels that contain spaces: split them with `|`, as in `data-labels="Class 1 | Class 2"`. A label that ends in a number needs a colon: `Room 12: 40`.

## Arrows

```html
<i data-link="#ask #shelf"></i>
<i data-link="#a #b" data-curve="arc" data-bend="-.3" data-dash="2 14" style="color:#c8102e;stroke-width:6"></i>
```

From the first element to the second, measured after layout, so they follow when things move. `data-curve`: `soft` (default), `straight`, `elbow`, `arc` (`data-bend` sets how much, minus bends the other way). `data-from`, `data-to`: `left right top bottom` choose the side. `data-head="none"` removes the head. `data-gap` sets the space at both ends.

## Scale and fit

```html
<h1 data-fit>Fills its parent's width</h1>             data-max="200" caps the size in px; data-fit="900" fits 900 px
<div data-scale="1975 2025" data-dir="y" style="height:1200px">
  <p data-at="1984">1984</p>                            sits at its true place; leave out data-dir for left to right
</div>
```

`data-at` puts the element's top left corner on the point. Add `transform: translate(-50%, 0)` or `translate(0, -50%)` to centre it.

## SVG helpers

Use these inside an `<svg viewBox>`.

```html
<path data-arc="cx cy innerR outerR from to" fill="…"/>          ring or pie part; degrees, 0 is up, clockwise
<path data-wave="x0 x1 y height count bottom" fill="…"/>         water with a wavy top, filled down to bottom
<g data-grid="columns rows dx dy"> <circle r="3"/> </g>          copies in a grid
<g data-ring="count radius from to"> <path d="…"/> </g>          copies around 0,0, turned outwards
<g data-scatter="count width height seed minScale maxScale"> … </g>  evenly scattered; the same every time
<g data-iso="unit originX originY">                              isometric blocks, shaded for you
  <g data-box="x y z width depth height" fill="#1b7f79"></g>     draw far blocks first
</g>
```

Move a group with `transform="translate(…)"` on an outer `<g>`.

## Restyling

Charts read CSS variables from any parent: `--accent` (highlight), `--mute` (the quiet ones), `--c1` to `--c6` (series), `--c1-text` to `--c6-text` (series label if the colour is too pale to read). Text takes `color` and `font-*` from the element.

Classes for the rest: `ig-bar ig-label ig-value ig-line ig-dot ig-area ig-axis ig-guide ig-slice ig-cell ig-bubble ig-flow ig-node ig-key ig-center ig-big ig-hi ig-link-line`.

```css
#speed { --accent:#e5532d; --mute:#d8c7b4; font-size:30px }
#speed .ig-axis { display:none }
#speed .ig-value { font-weight:800; font-size:44px }
```

## Commands

```
cs.py new NAME.html [--size share|a4|a4-wide|WxH] [--pages 2]
cs.py make NAME.html [--scale 2] [--map] [--check-page]
cs.py lookup NAME.html [--answers]
cs.py icons WORD...      cs.py fonts      cs.py doctor
```

`make` writes `NAME.final.html`, `NAME.pdf`, `NAME-1.png`, `NAME-2.png` ... It replaces those outputs each time and never changes your source or facts. Exit code 0 is clean, 1 means errors, 2 means that it could not run. With `--check-page`, 0 only means that the page was written. Set `IMAGE_BROWSER` to a browser's path if `doctor` finds none.

## Faults

| Report says | Do |
|---|---|
| icon is unknown | `cs.py icons WORD` with a simpler word |
| crosses the edge of a shape | move the words fully inside or outside; if it is meant, `data-ok="edge"` |
| cut off, or runs past the edge | cut words, or give the box more room. Never go below the text limits |
| overlap by W×H | move one by that much; if it is meant, `data-ok="overlap"` |
| hard to read, contrast | darken or lighten the text; or put it on a calmer area |
| chart has no width, no room | give the element a width; shorten the labels; `data-place="above"` |
| a line runs through words | give the text more width so it does not wrap, or move the line; if it is meant, `data-ok="overlap"` |
| arrowhead is too wide | `markerUnits="userSpaceOnUse"` on the marker |
| arrow crosses words | set `data-from`, `data-to`, or change the sign of `data-bend` |
| font is not inside the file | use a bundled family, or accept that only the PNG matches everywhere |
| columns run into each other | give the grid a `gap`, or the left column more width |
| larger than its box | remove the fixed height, or give the drawing that height |
| this page is empty | fill it, or delete its `<section class="page">` |
| almost no drawing | "One drawing" in `references/cheatsheet_forms.md`. A big thing built from HTML boxes counts when you put `data-ok="plain"` on it |
| PLAN has open lines | fill them at the top of the HTML; change the page if the answers do not match it |
| can destroy work or data | a short visible warning beside it, with `data-warn` on that element |
| on the page but not in the facts | correct the page; or add the fact with its source. Never add a fact just to silence the report |

If one is deliberate, put `data-ok="overlap"` on that element. Values: `overlap contrast clip small cover edge risk num stretch empty plain`; several can stand together.
