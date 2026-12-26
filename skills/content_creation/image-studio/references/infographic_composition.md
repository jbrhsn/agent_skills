# Composition

Contents: [One thing first](#one-thing-first) · [Order and grouping](#order-and-grouping) · [Space](#space) · [Sizes that read](#sizes-that-read) · [Long pages](#long-pages) · [Fixing a weak page](#fixing-a-weak-page)

## One thing first

Squint. One element should still win, and it should carry the message. Give it far more room than feels polite: often 40 to 60% of the canvas. Two strong things of equal size cancel each other.

Make differences obvious. Text at 30 px beside 34 px looks like a mistake; 30 beside 110 is a decision. Three or four sizes usually cover a page. More are fine when size itself shows data.

## Order and grouping

- Decide the path: what is seen first, second, third. Then check that size, contrast and position agree with it.
- Things that belong together sit close; unrelated things sit clearly further apart. The gap inside a group should be visibly smaller than the gap around it. This does the work that boxes usually do.
- Align to a few strong lines and let one element break them on purpose.
- Put labels on the thing they name. Join with a thin leader line only when there is no room.
- Large letters have built-in side space, so big titles look indented. Move them left by about 3 to 5% of the font size.
- Let a shape run off the canvas or pass behind another. It gives depth, and stops the page looking like boxes on a sheet. Keep words whole.

## Space

Empty space is a tool when it isolates something or means something, such as the 28 years in a true-scale timeline. It is a hole when it is what was left over. The fix for a hole is to enlarge the main thing, not to add filler.

Margins of about 5 to 7% of the width suit most pieces. A full-bleed picture needs margins only for its words.

Dense is fine if it is ordered. A field-guide plate or a transit map rewards a long look. Dense and equal is what tires people.

## Sizes that read

Most people see the piece on a phone, where 1080 px shrinks to about a third.

| Canvas | Body | Source line | Title |
|---|---|---|---|
| square, portrait, story (1080 wide) | 28–36 px | 20–22 px | 100–230 px |
| wide (1920x1080), on a slide or screen | 28–36 px | 20–22 px | 110–220 px |
| a4 (1240x1754), printed | 22–28 px | 16–18 px | 90–200 px |

Stories lose about 250 px at the top and bottom to the app's own buttons. Keep key words out of there.

Choose the shape by the content: tall for depth, height, steps or a scroll; wide for time, distance or a screen; square for one comparison.

## Long pages

Use `--size long` (1080xauto) or a fixed height. A long page needs a reason to keep scrolling: one continuous thing, such as a depth, a road or a day, that ties the top to the bottom. Change the density as it goes. Give a landmark at about every screen height, and a payoff at the end. Stacked unrelated sections are several posters, so make several.

## Placing with coordinates

On a fixed canvas, absolute positions are simple and exact. A dependable way:

1. One full-size `<svg class="art" viewBox="0 0 W H">` at the back, in the same coordinates as the canvas.
2. HTML text groups on top with `left`, `top` and `width`. Inside a group the text flows, so a line that wraps pushes the next one down instead of landing on it.
3. Write key coordinates in a comment ("the axis is x 810, the floor is y 988") and derive everything from them.

```html
<div style="position:absolute; left:60px; top:56px; width:960px; display:grid; gap:24px">
  <h1 data-fit>Fills the 960 px</h1>
  <p>Sits below the title, however tall that became.</p>
</div>
<div style="position:absolute; left:60px; bottom:48px; width:960px; display:grid; gap:20px">
  <p>The conclusion</p>
  <p class="source">Grows upwards, so it can never run off the page.</p>
</div>
```

A label on a drawing stands alone: give it a width that fits its longest line, and keep it fully inside one shape or fully outside.

**Estimate before you place.** A line holds about width ÷ (0.5 × font size) letters; for a wide or heavy face divide by 0.65, for a narrow one by 0.4. Height is lines × font size × line-height.

## Fixing a weak page

| You see | Try |
|---|---|
| Nothing stands out | Double the main element. Shrink or cut two others. |
| Looks like a slide | Remove the boxes. Let the drawing cross the text zone or the edge. |
| Looks empty | Enlarge the subject and crop into it. Do not add icons. |
| Looks busy | Cut a third of the words. Merge colours. Line up the edges. |
| Looks flat | Add one overlap, one big scale jump and one dark area. |
| Looks like a template | The idea is missing. Go back to the concept. |
