# Drawing with SVG

Contents: [Method](#method) · [Making shapes solid](#making-shapes-solid) · [Recipes](#recipes) · [Surface effects](#surface-effects) · [Views that explain](#views-that-explain) · [When a drawing fails](#when-a-drawing-fails)

A good flat drawing is a clear silhouette, two or three decisions about light, and a few details that only this object has. Start with the outline: detail does not rescue a wrong one. But an outline alone looks unfinished. A rounded rectangle is not yet a pot. A pot has a rim, a thick base, two handles with rivets, a highlight down one side and a shadow on the table.

Budget: 15 to 40 shapes for the main object, 5 to 15 for each of the others. That is still only a few hundred tokens. Look first in `dg.py things`: 31 objects are ready, and your own parts can go on top.

Put the name tag on the group: `<g data-is="pump">…</g>`. Lines stop at its real outline. Keep its name text outside the group if arrows should meet the drawing itself.

## Method

1. **Name what makes it recognisable.** A giraffe: long neck, sloping back, small horns, patches. A brewer: two stacked cups, a lid, drops. List three features and draw only those, a little exaggerated.
2. **Work around a local zero.** Put each object in `<g transform="translate(x y)">` and draw it around 0,0, with the ground or the centre at zero. Then it is easy to move, scale and reuse.
3. **Build from simple solids first.** Circles, rectangles and four-sided shapes; then replace the edges that need it with curves.
4. **Draw back to front.** Later elements cover earlier ones. In SVG, y grows downwards: the tip of a flame, a tree or rising steam has the smaller y.
5. **Reuse.** `<symbol id="j" overflow="visible">` with `<use href="#j" x= y=>` for repeats; `data-grid`, `data-ring` and `data-scatter` for many.
6. **Go big.** The main object often fills half the canvas and may run off it. A small drawing looks like an icon.

Path letters you need: `M` move, `L H V` lines, `C x1 y1 x2 y2 x y` curve, `Q x1 y1 x y` simple curve, `A rx ry 0 large sweep x y` arc, `Z` close. Lower-case letters are relative, which suits small parts. For mirrored objects, write the right side and mirror the numbers.

A thick stroke with `stroke-linecap="round"` is the easiest limb, pipe, branch, cable or road.

An arrow `<marker>` grows with the thickness of its line: on a 20 px stroke a normal head becomes a giant. Set `markerUnits="userSpaceOnUse"` and give its size in px, draw the head as a triangle, or use `data-link`.

## Making shapes solid

Choose where the light comes from once, usually top left. Then:

- **Two tones:** the shape in its colour, and a darker or lighter part on one side, clipped to the outline. This is enough for most things.
- **Side plane:** the same colour, darker, as a slanted face. A box becomes a building.
- **Metal and glass:** a gradient across the form with one bright band off-centre.
- **Contact:** a flat dark ellipse under a standing object keeps it from floating.
- **Outline or no outline:** choose one for the whole piece. If outlined, use one thickness.

Shift the hue in the shadow, not only the lightness: yellow towards orange, green towards blue.

## Recipes

Starting points to bend, not parts to paste. Change proportion, colour and pose to suit your piece.

```html
<!-- two-tone ball: clip a lighter, shifted circle into the outline -->
<clipPath id="ball"><circle cx="110" cy="110" r="90"/></clipPath>
<circle cx="110" cy="110" r="90" fill="#e5532d"/>
<g clip-path="url(#ball)"><circle cx="80" cy="80" r="100" fill="#f27a4f"/></g>

<!-- metal can: gradient across, ellipse on top -->
<linearGradient id="metal"><stop offset="0" stop-color="#7d8a87"/><stop offset=".2" stop-color="#f4f7f4"/><stop offset=".45" stop-color="#bcc6c2"/><stop offset=".8" stop-color="#73807d"/><stop offset="1" stop-color="#a5b0ac"/></linearGradient>
<path d="M20 30V170A80 22 0 0 0 180 170V30Z" fill="url(#metal)"/>
<ellipse cx="100" cy="30" rx="80" ry="22" fill="#eef2ee"/><ellipse cx="100" cy="32" rx="68" ry="16" fill="#26312f"/>

<!-- person: thick round strokes and a head. Move the arm and leg points to change the pose -->
<g fill="none" stroke="#1d3557" stroke-linecap="round" stroke-linejoin="round">
  <path d="M0 64V108" stroke-width="34"/><path d="M-8 112-14 172M8 112 16 172" stroke-width="17"/>
  <path d="M-12 62-34 92-22 118M12 62 40 48 52 18" stroke-width="13"/></g>
<circle cy="22" r="19" fill="#1d3557"/>

<!-- tree: dark crown, lighter circles up and left; ground at 0 -->
<path d="M-9 0C-6-50-6-70 0-110 6-70 6-50 9 0Z" fill="#5b3a21"/>
<g fill="#2f6b3c"><circle cx="-34" cy="-100" r="36"/><circle cx="34" cy="-106" r="40"/><circle cy="-140" r="46"/></g>
<g fill="#4f9150"><circle cx="-40" cy="-110" r="22"/><circle cx="22" cy="-118" r="24"/><circle cx="-10" cy="-154" r="28"/></g>

<!-- leaf: outline, one lighter half, veins -->
<path d="M0 0C-70-50-60-140 0-190 60-140 70-50 0 0Z" fill="#2f6b3c"/><path d="M0 0C60-50 50-140 0-190Z" fill="#3f8550"/>
<path d="M0 20V-170M0-40 34-66M0-40-34-66M0-80 38-108M0-80-38-108" fill="none" stroke="#bcd9a4" stroke-width="4" stroke-linecap="round"/>

<!-- drop; flame: wide at the base, tips point up. Under a pot, let the tips lick in front of its base -->
<path d="M50 10C80 56 92 76 92 100a42 42 0 0 1-84 0C8 76 20 56 50 10Z" fill="#3f8fb5"/>
<path d="M190 146c-46 0-56-34-46-62 8 12 14 14 20 14-6-40 14-70 40-88 0 34 40 50 40 92 0 28-22 44-54 44Z" fill="#e5532d"/>

<!-- building with a side plane and a grid of windows -->
<path d="M20 220V60H140V220Z" fill="#d46a4c"/><path d="M140 220V60L200 90V220Z" fill="#a94a33"/>
<g transform="translate(36 80)" fill="#ffe3b0"><g data-grid="3 3 34 44"><rect width="20" height="26"/></g></g>

<!-- gear: teeth on a ring; the arc leaves the hole -->
<g fill="#46385a"><g data-ring="10 62"><path d="M-14 12-10-16H10L14 12Z"/></g><path data-arc="0 0 26 66 0 360"/></g>

<!-- layers of distance: paler far away, darker near -->
<path d="M0 0H540V200H0Z" fill="#f6c790"/>
<path d="M0 120 90 50 170 110 270 30 390 120 460 80 540 130V200H0Z" fill="#c99aa0"/>
<path d="M0 150C90 110 160 170 260 140S430 120 540 160V200H0Z" fill="#86607f"/>
<path d="M0 180C120 150 220 195 330 172S480 165 540 186V200H0Z" fill="#46385a"/>
```

Water with a surface: `data-wave`. Isometric blocks: `data-iso` with `data-box`. For a small familiar object such as a cup or a bus, an icon at large size with `data-look="fill"` can be the base for your own additions.

## Surface effects

```html
<!-- halftone dots and hatching: fill a second copy of the shape -->
<pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="7" cy="7" r="3.4" fill="#1d3557"/></pattern>
<pattern id="hatch" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V10" stroke="#1d3557" stroke-width="3"/></pattern>

<!-- print grain: filter="url(#grain)"; lower the last number (1.05) for less -->
<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="4"/>
  <feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.6 1.05"/><feComposite in2="SourceGraphic" operator="in"/><feBlend in2="SourceGraphic" mode="multiply"/></filter>

<!-- wobbly, hand-cut edge: put it on a group of shapes, never on small text -->
<filter id="ink"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="2"/><feDisplacementMap in="SourceGraphic" scale="7"/></filter>

<!-- light in the dark -->
<radialGradient id="glow"><stop offset="0" stop-color="#ffe9a8"/><stop offset=".4" stop-color="#ffd36b" stop-opacity=".45"/><stop offset="1" stop-color="#ffd36b" stop-opacity="0"/></radialGradient>
```

Filters turn into pixels in a PDF. For print, prefer patterns.

## Views that explain

| To show | View | How |
|---|---|---|
| what is inside | cutaway | draw the whole outline, then a lighter interior with a thick cut edge |
| how parts fit | exploded | move the parts along one axis, keep them aligned, join them with a thin line |
| layers, depth | cross-section | full-width bands, with the surface line strongest |
| a system or place | isometric | `data-iso`, far blocks first |
| a small detail | magnifier | circle with a clip, the detail redrawn at 4 times the size, a line back to its place |
| motion | repeats | the same object 3 to 5 times, fainter towards the past |
| size | side by side | one ground line, one scale, one familiar thing |

## When a drawing fails

Cover the label. If you cannot tell what it is:

1. Exaggerate the most typical feature. Remove two others.
2. Change to the view where it is most familiar: a bicycle from the side, a table from slightly above.
3. Simplify to a silhouette in one colour.
4. Still wrong after two tries? Use the icon, very large. Or change the concept to something you can draw well. Diagrams, objects, plans, maps of blocks and sections suit SVG. Portraits, hands and realistic animals do not.
