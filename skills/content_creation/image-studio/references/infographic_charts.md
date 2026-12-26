# Showing numbers

Contents: [Do you need a chart?](#do-you-need-a-chart) · [Choose by question](#choose-by-question) · [Truth](#truth) · [Clear and strong](#clear-and-strong) · [Make it belong](#make-it-belong) · [Drawing your own](#drawing-your-own)

## Do you need a chart?

- One number: set it huge, and put it beside something known.
- Two numbers: say the ratio, or draw two things at true size.
- Three or more: the pattern is the point, so use a chart.
- Many exact values to look up: a table with good type is better than a chart.

## Choose by question

| The viewer asks | Good answers | Tag |
|---|---|---|
| Which is biggest? | sorted bars; bubbles if the differences are huge | `bar`, `bubbles` |
| How did it change? | line; columns for few periods | `line`, `area`, `column` |
| Who went up or down? | slope; two dots and a line | `slope`, `dumbbell` |
| What share? | one stacked bar; a ring for 2 to 4 parts; 100 squares | `stack`, `donut`, `waffle` |
| How many people out of ten? | counted figures | `icons` |
| Where does it go? | flow | `flow` |
| When, how far apart? | true-scale line | `data-scale` |
| How large, really? | the objects at one scale | draw it |

A donut with seven slices, or lines for categories that have no order, answer nobody's question. Bars do.

Every tag, with its options, is in the toolkit reference.

## Truth

These follow from firm rule 2.

- Bars, columns and areas start at zero. A line may start higher; then say so on the chart.
- Circles, squares and pictures are compared by **area**. For twice the value, multiply the width by 1.41, not by 2.
- Do not stretch a picture as a bar unless only its height changes and its width stays the same. Stacking repeated units is safer.
- Equal time steps get equal distance. Show gaps in the data as gaps.
- Parts of a whole add up. If rounding makes 99 or 101, say so.
- One scale per chart. Two vertical axes can prove anything.
- Compare like with like: per person, per year, adjusted for prices. Say which.
- Say when the drawing is not to scale: "Animals drawn larger than life".
- A surprising figure needs its base: "24% of 522 litres a day, 762 homes".

## Clear and strong

- Sort by value unless the order means something, such as age or time.
- Colour the one item the title talks about. Leave the rest quiet: `*` in `data-values` does this.
- Label directly. Drop the axis, grid and legend when the values are written on the marks.
- Make the chart big. A chart in a small card is a decoration.
- Write the insight on the chart, at the place where it happens: a short note and a thin line to the point.
- Fewer decimals. 24% beats 23.87%, unless the decimals are the story.

## Make it belong

A chart does not have to look like software made it. Give it the shape of its subject, and keep the scale honest:

- layers in a tank, where height is share
- jumpers above the ground, where height is metres
- a road, where length is time
- a stack of coins, each one the same amount
- the chart as large as the page, with the words standing on the bars

Decide the scale first and write it in a comment: `/* 1 m = 97 px, ground at y 980 */`. Compute every position from it. Check one value by hand at the end.

## Drawing your own

The tags cover common forms. For anything else, compute positions in a small inline script in the page, or by hand, and draw them in SVG. A script may run while the page is built. It must not load anything.

```html
<svg id="dots" viewBox="0 0 900 600"></svg>
<script>
  // 762 homes, one dot each; the first 91 (12%) are the leaks
  const s = document.getElementById('dots');
  for (let i = 0; i < 762; i++) {
    const c = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    c.setAttribute('cx', 12 + (i % 38) * 23.5); c.setAttribute('cy', 12 + Math.floor(i / 38) * 28);
    c.setAttribute('r', 8); c.setAttribute('fill', i < 91 ? '#e5532d' : '#c9b9a6');
    s.append(c);
  }
</script>
```
