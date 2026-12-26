# Forms: how each answer looks

Choose by the way people look for it.

| The reader asks | Form | Make it work |
|---|---|---|
| What is the command, shortcut or word for...? | Task left, answer right | Sort by situation, not alphabet. The answer is the loud part. Rows, not cards. |
| What do I do now? | Steps in order | 3 to 6 steps, a verb first. A line, path or object can carry the order instead of numbers. |
| Which one should I use? | A path of questions, or a comparison | Start from what the reader knows. At most three levels. Every end is an answer. |
| How do I work it out? | Formula, then the same with numbers, then the result | All three aligned, so the eye can match the parts. |
| Which part is which? | Drawing with labels at the parts | Label the thing itself. No separate legend with numbers. |
| Why did it fail? | What you see, why, what fixes it | The exact message or symptom is the heading. |
| What does it look like? | A tiny real example with its result | Real rows, a real sentence, a real shape. Put the result beside the code. |
| How much is...? | A scale or conversion table | To scale when size matters. Give both directions if people need both. |
| When? | A line or wheel of time | At true distances. Mark the present or the start. |
| What goes with what? | Small matrix | Only for two real dimensions. Say "no" in words or shape, not by an empty cell. |

## Rules that decide most pages

- **Same questions, one block.** Eight shortcuts are one table with eight rows. They are not eight cards.
- **Show before you explain.** Input, result, then a few words. If a picture can show it, cut the sentence.
- **The drawing carries the facts.** Labels, counts, order and proportions in it are true. A net that shows 6 fish must say 6. A drawing that only decorates loses its place.
- **Tables:** columns as wide as their content, a real `gap`, numbers right-aligned or aligned at the unit, one strong rule instead of a box around every cell. The column people search in comes first and is bold.
- **Unequal blocks.** The first need gets the most space. Equal boxes say that all things matter the same, which is almost never true.
- **Two pages:** each page works alone, because people save one of them. Page 1 holds what is needed daily, page 2 the rescue or the detail. Continue the same look; do not repeat the big title.

## One drawing

Page 1 needs one. Find the row for your topic, then draw that and nothing more general.

| Topic is about | Draw | Answers sit |
|---|---|---|
| Commands, code | The thing **before and after**: files, rows, text, commits as real blocks, one missing, moved or changed | on the arrow between the two states |
| An object, tool, body part | Its outline, large, simplified, seen from the useful side | at the parts, joined by short lines |
| Amounts, limits, sizes | The things **to scale** beside each other, or one scale | at their true height or length |
| Time, seasons, order | A line, wheel or path at true distances | at their moment |
| A choice | A road that forks, each end showing its result | at the forks and ends |
| Rules, grammar, words | One real example at poster size, taken apart | under each part |

The technique that keeps labels in place: give the SVG a `viewBox` equal to its size in px. Then 1 unit is 1 px, and text sizes in it are true.

```html
<svg viewBox="0 0 960 420" width="960" height="420" style="display:block">
  <g fill="none" stroke="var(--ink)" stroke-width="8">
    <circle cx="130" cy="210" r="70"/><circle cx="430" cy="210" r="70"/><circle cx="730" cy="210" r="70" stroke-dasharray="14 12"/>
    <path d="M200 210H360M500 210H660"/>
  </g>
  <path d="M730 125C700 30 460 30 432 122" fill="none" stroke="var(--ink)" stroke-width="8"/>
  <text x="580" y="40" text-anchor="middle" font-size="34" font-weight="700" fill="var(--ink)">what brings it back</text>
  <text x="730" y="330" text-anchor="middle" font-size="28" fill="var(--ink)">what is now gone</text>
</svg>
```

- Plan it on paper numbers first: list each shape with x, y, width, height. Shapes that touch share an edge number.
- Room for words: a letter is about 0.55 of the font size wide, a code letter 0.62. `git reset --soft` at 30 px needs 16 × 30 × 0.62 = 300 px. Text in SVG does not wrap: one `<text>` for each line.
- Lines end 10 px before the words. Shapes and lines never run behind words.
- Simple and true beats detailed: 5 to 20 shapes, thick lines, two or three colours.

## Layouts that hold text of unknown height

These are techniques, not designs.

```css
/* page as rows: the parts take what they need, the middle takes the rest */
.page  { display:grid; grid-template-rows:auto 1fr auto; gap:32px; padding:56px 60px }
/* rows whose answers all start at one line, close to the questions; they spread over the free height */
.rows  { display:grid; grid-template-columns:fit-content(46%) minmax(0,1fr); column-gap:40px; align-content:space-between; row-gap:12px }
.row   { display:grid; grid-template-columns:subgrid; grid-column:1/-1; align-items:baseline }
/* a band to the page edges inside a padded page */
.band  { margin:0 -60px -56px; padding:32px 60px 44px }
```

Labels on a drawing: put the drawing and its labels in one box with `position:relative` and a fixed height. Give each label `left`, `top` and a `width`, and keep 12 px free around it. Text that runs on belongs in the grid beside it.

Answers pushed to the far right edge make the eye cross an empty gap in every row. Start them close to the question.

A page with a hole at the bottom needs a bigger main thing, not more text. A page that overflows needs fewer facts, not smaller type.
