# All tags

Contents: [Things and places](#things-and-places) · [Lines](#lines) · [Callouts](#callouts) · [Ready objects and icons](#ready-objects-and-icons) · [Shapes that need arithmetic](#shapes-that-need-arithmetic) · [Text](#text) · [Allowing something on purpose](#allowing-something-on-purpose) · [Faults](#faults)

Every tag is optional and every result can be styled. Without them, the page is ordinary HTML.

`#canvas` has the size from `<html data-size="1920x1080">`, `position:relative`, and cuts off at its edges. For free drawing put one `<svg viewBox="0 0 1920 1080" width="1920" height="1080" style="position:absolute;inset:0">` in it; its numbers are then page px.

## Things and places

```html
<div data-is="cache">…</div>          <g data-is="cache">…</g>
<div data-arrange="right" style="position:absolute;left:100px;top:260px;width:1720px;height:700px">
  <div data-is="app">…</div>  <div data-is="cache" data-nudge="0 40">…</div>  <div data-is="db" data-put="80 50">…</div>
</div>
```

| `data-arrange` | Places its things |
|---|---|
| `right` `down` `left` `up` | along the arrows, few crossings |
| `ring` | in a circle, in the order of the links |
| `hub` | the most connected one in the middle |
| `lanes` | columns, one per thing; links run between them from top to bottom in the order written. `data-top="20"` `data-bottom="8"` keep room, in percent |

It uses the links and the sizes of the things; it never changes a thing. `data-nudge="dx dy"` moves one afterwards, `data-put="x y"` fixes its middle in percent of the area. Only HTML elements are placed: wrap a drawing in `<div data-is="…"><svg …>`.

`dg.py suggest NAME.facts` prints several arrangements with positions to copy.

## Lines

`data-link`, `data-say`, `data-curve` and their options, and `data-line` for your own paths: see `references/diagram_lines.md`.

## Callouts

```html
<div data-callout="valve" data-tip="50% 10%" style="left:900px;top:200px;width:300px"><b>Safety plug</b> Gives way first.</div>
```

A thin line from the words to that part. `data-tip` is the exact spot in the part; without it, the middle. Colour with `data-line-color` or `[data-callout]{color:…}`, thickness with `stroke-width`. Put callouts on the side of their part, in the same order from top to bottom, and the lines never cross.

## Ready objects and icons

```html
<g data-thing="phone" transform="translate(400 900) scale(.8)" style="--t1:#111;--t2:#fff"><text y="-300" text-anchor="middle">Pay</text></g>
<i data-icon="drop"></i>   <i data-icon="drop" data-look="fill"></i>   data-look: fill or duotone
<svg …><use data-icon="drop" x="40" y="20" width="60" height="60" fill="#24439b"/></svg>
```

`dg.py things` says for each object its size, colours and named parts. The zero point is the middle of the ground line unless it says centred. What you write inside lies on top.

## Shapes that need arithmetic

```html
<path data-arc="cx cy innerR outerR from to" fill="…"/>          degrees, 0 is up, clockwise
<path data-wave="x0 x1 y height count bottom" fill="…"/>         water with a wavy top
<g data-grid="columns rows dx dy"> <circle r="3"/> </g>
<g data-ring="count radius from to"> <path d="…"/> </g>          copies around 0,0
<g data-scatter="count width height seed minScale maxScale"> … </g>
<g data-iso="unit originX originY"> <g data-box="x y z width depth height" fill="#1b7f79"></g> </g>     far blocks first
```

## Text

`<h1 data-fit>` fills the width of its parent; `data-max="120"` is the largest size. Texts that follow each other go in one positioned box with `display:grid; gap`, so they cannot collide.

## Allowing something on purpose

`data-ok="…"` on the element, one or more words: `through` (line over a thing), `cross`, `stacked` (two lines on one way), `overlap`, `ends` (arrow that ends free), `move` (jumps between steps), `small`, `contrast`, `clip`, `cover`, `edge`. On `#canvas`: `boxes` (the things truly have no shape), `ground` (cream or navy belongs to the subject). Use it for things you meant, not to silence a fault.

## Faults

| Message | Usual cause |
|---|---|
| nothing has `data-is="…"` | the name in the link differs from the tag |
| the things do not fit side by side | area too small, or things too large: enlarge the area first |
| places HTML elements only | an SVG group inside `data-arrange`; wrap it in a `<div>` |
| a drawing jumps when a font loads | give the text box a width |
