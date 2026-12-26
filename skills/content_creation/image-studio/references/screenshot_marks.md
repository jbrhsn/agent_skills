# Screenshots: crop, mark, label

## Crop

- By words: `data-crop="Danger zone | Delete account"` keeps the smallest area around all named words, with a margin. Words inside one card keep the whole card. `data-pad="40"` sets the margin yourself.
- Both ends of a wide row: `data-crop="Name | public-assets || Access | Public"`. `||` separates the parts; all show the same rows, the middle is left out with a visible tear. A row that lies between the named ones shows too, so name its words as well (`New boards are | Guests may invite others | Who can export || …`), or its label is cut at the tear. The letters become two to four times larger. Not together with `data-shape` or `data-link`.
- By numbers, in pixels of the original: `data-crop="268 628 440 142"` (x y width height). `SC look` prints where the words are.
- `data-shape="16:9"` widens the crop to a shape, so that it fills its place.
- Never set `object-fit: cover`, a filter, or both width and height on the picture.

How close? `look` tells how many pixels of the original may be shown on a 1080 px canvas. Letters in the picture should be 26 px or more there. "Nobody can read them" is solved by a closer crop, not by a larger canvas.

**Several buttons alike?** The picture must show whose button it is: `data-crop="github-sync || Revoke near github-sync"`, and mark `Revoke near github-sync`.

A crop may cut through empty space or a field, never through words.

## Name the target by its words

`data-on="Save changes"` finds the words, and the whole button when they sit in one. When it is not unique:

| Write | Meaning |
|---|---|
| `Revoke near github-sync` | the one closest to those words, usually in the same row |
| `Revoke#2` | the second one from the top |
| `data-at="640 212 48 48"` | an icon or a face without words, in pixels of the original |

`SC find shot.safe.png "Revoke near storage"` tells the place before you build. `SC zoom shot.safe.png "Revoke near storage"` writes a close-up for your eyes.

## Which mark

| Mark | Good for |
|---|---|
| `box` | buttons, fields, areas |
| `loop` | one value, informal look |
| `underline`, `fill` | words inside a sentence, code |
| `bar` | several lines |
| `number` | steps, or explanations below the picture; `data-n="3"` sets it by hand |
| `spotlight` | a busy screen; everything else goes darker |
| `arrow` | joins a label to its target, together with another mark or alone |
| `none` | only the label |

Combine with a space: `data-mark="box arrow"`. Two or three marks per picture. Numbers in the picture must match the numbers in your text.

## Labels

- A label never repeats the words it points at; that is an error in the report. More than 14 words is an error too. For a mark alone write `<i data-on="Save" data-mark="box"></i>`; an `arrow` always needs a label.
- Text inside `<i data-on>` is placed on a free spot beside the target, in the picture or on the free ground next to it. A picture that is narrower than the canvas leaves room for labels at its side. Prefer a side with `data-place="right"` (`left`, `above`, `below`).
- "Covers other content" or "does not fit": shorten it, or move it out: `<p data-on="Save" data-in="#s" data-mark="box arrow">...</p>` stays where your layout puts it, and the arrow crosses to the target.
- Style with CSS: `--mark` (colour), `--mark-ink` (text on it), `--mark-width` (a plain number, no `px`), `--mark-gap`, `--mark-radius`, `--dim`, and the classes `.sc-label`, `.sc-num`, `.sc-box`. Set `--mark` on `#canvas`.

## Overview and detail

```html
<div id="all" data-shot="shot.safe.png" data-ok="small"></div>
<div data-shot="shot.safe.png" data-crop="Subscribers | down 3%" data-shape="2:1" data-link="#all"></div>
```

`data-link` draws the frame on the overview and joins both. The detail is at least twice as large as in the overview, and shows one whole card or panel and nothing of its neighbour: name the first and the last words of the card, or give the numbers of its edges. Leave the space between them free of text.

## Before and after

Give both `data-pair="a"`, the same width, and crops of the same size around the same place. Mark only what changed. Write what changed, not "improved".
