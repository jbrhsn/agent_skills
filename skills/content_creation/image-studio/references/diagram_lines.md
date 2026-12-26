# Lines, arrows and their words

Contents: [Attaching](#attaching) · [Shape](#shape) · [Words](#words) · [Look](#look) · [When a line goes wrong](#when-a-line-goes-wrong) · [Drawing a line yourself](#drawing-a-line-yourself)

## Attaching

```html
<i data-link="app > cache" data-say="asks first"></i>      >  <  <>  or  -  for no arrowhead
```

The names are the `data-is` tags. The line leaves at the true outline of the drawing, chooses facing sides, goes round other things and words, and shares a side with its neighbours. Links there and back run as a pair. So first write only the link. Add options when you see a reason.

| Option | Does |
|---|---|
| `data-from="right"` `data-to="top"` | side of the first and of the second thing: left, right, top, bottom |
| `data-at="70"` | how far along that side, in percent |
| `data-gap="14"` | distance between line and thing |
| `data-head="none"` | no arrowhead |

## Shape

`data-curve` on one line, or on `#canvas` for all: `soft` (default), `straight`, `elbow` (right angles; round them with `data-round="40"`), `arc`. `data-bend=".3"` changes the depth of a soft line or arc; a negative number bends an arc the other way.

One shape for all lines looks intended. A second shape should mean something.

## Words

- `data-say` puts words beside the middle of the line, where nothing else is. Move them with `data-say-at=".3"` (0 is the start) and `data-say-side`: `left` or `right` for a line that runs up or down, `top` or `bottom` for one that runs sideways. If that place would cover something or leave the canvas, the words go to a free place on the same line, if there is one.
- Two or three words, a verb first: "asks for", "only when empty". A line needs no word if both ends make it obvious.
- Style all with `.dg-say { font-size:36px; font-weight:600; max-width:8em }`. Colour for one line: `style="--say:#fff"`.
- Words need room. If a label is squeezed, move the things apart before you make the words small.

## Look

```css
[data-link] { color:#24439b; stroke-width:6 }
.main { stroke-width:14 }            /* <i data-link=… class="main"> */
```

- Three thicknesses at most: the main path, the rest, and hints.
- Different kinds of line differ in two ways: colour and dash, or colour and thickness. `data-dash="2 18"` makes dots, `"24 16"` dashes.
- `data-unsure` draws a dashed line with a "?" for a link that is not known.
- `data-flow` sends dots along the line (`data-flow="5"` for five, `data-time="3"` seconds). Only where movement is the point.

## When a line goes wrong

| You see | Do |
|---|---|
| It crosses another line | Swap or move one thing. `dg.py suggest NAME.facts` shows places with fewer crossings |
| It makes a long detour | Free the straight way, or set `data-from` and `data-to` |
| It runs through a thing | Same; or move the thing by its own width |
| Several arrows crowd one side | Send one to another side; put the partner on that side |
| It stops too far away | The group holds something invisible or a text below the drawing. Put the text outside the `data-is` group |
| Its words stand nearer to another line | The check says so. `data-say-at` nearer to one end, or the other `data-say-side`; giving line and words one colour helps too |
| It must cross | Near a right angle, away from words. In a real place that is normal: `data-ok="cross"` |
| Two changes did not help | The arrangement is wrong, not the line. Move the hub to the middle, or cut a link |

## Drawing a line yourself

For a line with character, such as a river, a pipe or a hand-made stroke:

```html
<path data-line="sea > cloud" d="M200 800C260 500 500 420 700 380" fill="none" stroke="#0b5" stroke-width="10"/>
```

Draw it from the first thing to the second. It gets an arrowhead and is checked like the others. Add `data-ok="through ends"` when it runs on top of the drawing on purpose. A label for it is your own text, and nobody compares it with the facts: check it yourself. Give it the `data-step` of its line, or it stands there too early; keep it off the arrowhead by about its own height. **Pipes and cables:** draw one path from start to end; pieces that end next to each other leave gaps. The check mentions gaps between thick lines.
