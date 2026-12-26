# Infographic Studio

The outcome: one picture that a stranger understands in five seconds, remembers tomorrow, and could not mistake for a template.

You write ordinary HTML, CSS and SVG. There is no theme and no layout to fill in. The scripts do the parts that are tedious or easy to get wrong: chart geometry, icons, arrows, embedded fonts, and measuring the result.

## Four firm rules

1. **Never invent** a number, date, quote or source. If one is missing, ask, or leave it out and say so. Textbook facts, such as water boiling at 100 °C, are fine; tell the user which ones you did not look up.
2. **Charts tell the truth.** Bars start at zero, area matches value, and an illustration that is not to scale says so.
3. **Never overwrite the user's files.** New work gets a new name.
4. **The result works offline.** No remote fonts, images or scripts.

Everything else in this flow is a default with a reason. When the subject gives you a better reason, break it.

## Workflow

`SKILL` is the folder of image-studio, in which `SKILL.md` lies. Run scripts with `uv run` or `python3`.

**Where things lie.** Work in a subfolder of the user's project named after the product, `infographic/`. Beside the page lie only the page, its notes and the final files; everything on the way is in `_work/`, also your own crops and tests. **Going on with work begun before?** `python3 SKILL/scripts/infographic/ig.py next` says where things stand and what comes next.

### 1. Find the message

Write one sentence the viewer should repeat to a friend. "Water use at home" is a topic. "The toilet drinks first" is a message. Choose the few facts that prove it and cut the rest. Note where each fact came from.

**Work the claim out before you design it.** With data, calculate the total, the share and the order yourself. If the user's claim does not hold ("most of the money" when it is most of the pieces), say so and use the true one: a share of units is not a share of money, and a growth of 50% is not 50 points. **Two groups of a survey:** a small gap between small groups can be chance. As a rough limit, with about 100 people in each group call anything under 14 points "much the same", with 400 under 7, with 1,000 under 5; say what you did. Two groups are not a before and after either. With web access, look up figures that you did not get from the user.

If the user gave a brand, a size, exact words or a reference picture, that decides. A `brand/` folder in the project is linked by `new` by itself; its `DESIGN.md` then decides colours and typefaces. If they did not name a size, use portrait 1080x1350. For paper use `a4` and `make --pdf`; the PDF is a true A4 page. Print and screen both wanted: make it for the paper, the PNG serves the screen.

### 2. Find the idea

Write three concepts, one line each: **what the viewer sees, and how that picture itself carries the message.** The first is usually the one everyone would make, such as a title over a row of cards. Let it go unless it wins on merit.

Test: take the words away. If the picture still says something about this subject, it is an idea. If it would fit any subject, it is decoration.

Read [references/infographic_concepts.md](references/infographic_concepts.md) here unless the idea is already strong. It is the step that decides whether the result is memorable.

### 3. Decide the look

Take colour, type and shape from the subject's own world: its materials, places, tools, signs and printed matter. Write the choice in one line before any CSS, such as "matchbox label: red, yellow, cream, tall condensed capitals".

Choose the ground colour first and say what in the subject it comes from. Left undecided, it nearly always becomes dark navy or slate with cream text and one orange accent, whatever the topic. That look belongs to night, space or deep water. For anything else, look again: enamel, leaf, brick, sky, paper, rust, tile.

[references/infographic_style.md](references/infographic_style.md) covers type, colour, texture, and the habits that make work look machine-made.

### 4. Build

```bash
python3 SKILL/scripts/infographic/ig.py new NAME.html --size portrait   # blank canvas: square, story, wide, long, a4, 1200x628, 1080xauto
# a story: keep words out of the top and bottom 250 px, where the app puts its buttons
python3 SKILL/scripts/infographic/ig.py fonts                           # bundled families
python3 SKILL/scripts/infographic/ig.py icons water leak pipe           # icon names; 1,512 available
```

**See the level first.** Open one finished piece in `assets/infographic/examples/`, the `.png` and the `.html`, also when you have no browser. Skipping this is the main reason drawings come out plain: `kaappi` (an object cut open), `household-water` (data as an object), `jump-height` (comparison), `india-moon` (timeline), `open-book-rag` (an idea or process). Take its ambition and technique, never its layout or colours.

**Then stage it.** Write the plan as a comment at the top of the file: what the main picture is, and the x, y, width and height of each block. Three things decide most results:

- **The main picture is huge.** It takes half the canvas or more, and may run off an edge. A small drawing between small labels looks like a manual.
- **It is drawn, not hinted at.** Give it a true outline, light and shadow, and three details that only this object has.
- **Words cannot collide.** You cannot see how tall text becomes, so do not guess `top` for each piece. Put texts that follow each other in one positioned `<div>` with a width and `display:grid; gap; grid-template-columns:minmax(0,1fr)`, so long lines wrap. The closing texts and the source line are one group: anchor it with `bottom`, so it grows upwards. A source line with its own `top` is the most common collision. Give big titles `data-fit`. Leave a free band of about 60 px between groups.

Short tags save you the arithmetic, and all of them can be restyled or ignored:

```html
<h1 data-fit>Fills the width</h1>
<i data-icon="drop" data-look="fill"></i>
<div data-chart="bar" data-values="Shower 46 | Toilet 31*" data-unit="%"></div>
<i data-link="#step1 #step2" data-curve="soft"></i>
<div data-scale="1990 2025"><b data-at="2007">2007</b></div>
```

Open what the piece needs:

| When | Read |
|---|---|
| You use any `data-*` tag beyond these | [references/infographic_toolkit.md](references/infographic_toolkit.md) |
| You draw an object, scene, cutaway or texture | [references/infographic_drawing.md](references/infographic_drawing.md) |
| You place things: focus, spacing, reading order, long pages | [references/infographic_composition.md](references/infographic_composition.md) |
| You show numbers | [references/infographic_charts.md](references/infographic_charts.md) |
| You write the title, labels or source line | [references/infographic_copy.md](references/infographic_copy.md) |
| You want to see the decisions behind six finished pieces | [references/infographic_examples.md](references/infographic_examples.md) |

### 5. Check and fix

```bash
python3 SKILL/scripts/infographic/ig.py make NAME.html          # NAME.final.html + NAME.png + report
python3 SKILL/scripts/infographic/ig.py make NAME.html --map    # also prints the layout as text, for models without vision
```

- **Errors** are faults a viewer would see: cut-off or overlapping text, weak contrast, unknown icons. Fix them all. If one is deliberate, add `data-ok="overlap"` (or `contrast`, `clip`, `small`, `cover`, `edge`) to that element.
- **Notes** are questions. Answer them with your eyes, not by obeying.
- **Then look at the PNG.** The report cannot see an ugly drawing, a dull page or a wrong idea.

No browser? `python3 SKILL/scripts/shared/browser_setup.py --check` says what is missing; with the user's yes, the same command without `--check` installs one into the project (about 100 MB). `IMAGE_BROWSER=/path/to/chrome` points to another one. Still none: `make` (or `make --check-page`) says NOT CHECKED YET and writes `NAME.final.html` and `_work/NAME/check.html`. Open the check page with any browser tool, read `window.igReport` and take a screenshot; then continue as above. With no browser tool either, deliver the HTML and say it has not been seen.

Ask these of the picture:

1. Does one thing win at arm's length, and is it the message?
2. Would the picture alone hint at the subject?
3. Is there a detail someone would point at?
4. Could this layout hold a different topic unchanged? If yes, go back to step 2.
5. Is every drawn object recognisable without its label?
6. Does the drawing itself tell the truth? Trace each arrow, gradient, level and order from cause to effect. A beam that turns red towards the sun, or a flame that points down, teaches the opposite.
7. Can every number be traced to its source?

Fix the weakest answer first. A clean report on a dull picture is not finished: enlarge or redraw the main thing before you nudge labels. Then run `make` again. Stop when it is clean and strong. After three rounds with the same fault, change the approach, not the pixels: simplify the drawing, cut words or move the block.

### 6. Deliver

Give the PNG and `NAME.final.html`, and a PDF (`--pdf`) if it will be printed. Say in one or two lines what the idea is. Name anything missing, assumed or unchecked.

**Then stop and wait for the user's yes.** Show the final files and ask whether this is the version they want. Your own judgement or silence is not a yes. Changes wanted: change the page and `make` again. Only after the yes:

```bash
python3 SKILL/scripts/infographic/ig.py clean NAME.html                       # removes _work/, keeps the final files and the page
python3 SKILL/scripts/infographic/ig.py clean NAME.html --drop OTHER.html     # also removes a version they did not choose; none wanted: clean --drop NAME.html
```

Helper scripts, crops or tests of your own still in `_work/`? Add `--all`. It refuses while something is unfinished or out of date, and says what to do. Tell the user in one line what was removed.

