# Diagram Studio

The outcome: a diagram that is true, that a stranger can follow without help, and that looks made for its subject.

Three jobs, kept apart. **Facts:** you write a short list, and the check compares the drawing with it. **Places:** the script can suggest them, or you choose. **Look:** ordinary HTML, CSS and SVG, completely yours. There is no theme and no set of diagram types.

## Four firm rules

1. **Never invent** a thing, a link, a number or a source. If one is missing or unclear, ask, or mark it with `?` and say so.
2. **The diagram tells the truth.** Every arrow points the way things really go. "Not to scale" and "simplified" are said when they matter.
3. **Never overwrite the user's files.** New work gets a new name.
4. **The result works offline.** No remote fonts, images or scripts.

Everything else here is a default with a reason. When the subject gives you a better reason, break it.

## Workflow

`SKILL` is the folder of image-studio, in which `SKILL.md` lies. Run scripts with `uv run` or `python3`.

**Where things lie.** Work in a subfolder of the user's project named after the product, `diagram/`. Beside the page lie only the page, its notes and the final files; everything on the way is in `_work/`, also your own crops and tests. **Going on with work begun before?** `python3 SKILL/scripts/diagram/dg.py next` says where things stand and what comes next.

### 1. One question

Write the one question the diagram answers. "Our payment system" is a topic. "What happens after you enter your PIN?" is a question. If one sentence or a small table answers it better, tell the user.

### 2. Facts first

```bash
python3 SKILL/scripts/diagram/dg.py new NAME.html --size landscape   # square, portrait, story, wide, a4, a4-landscape or 1600x1200
```

Instagram: `portrait` (4:5), for several steps the step pictures as a carousel. Video or slides: `wide`. Article: `landscape`. A printed page, a handbook: `a4` or `a4-landscape`, and `make --pdf`. A size the user names decides.

This makes the page and `NAME.facts`. Fill in the facts before you draw:

```
question: Why is the second request faster?
db = Main database                         # short name = what the reader sees
app > cache : asks first                   | user's notes, line 4
cache > db : only when empty               | user's notes, line 5
? db > cache : fills it                    # not confirmed: drawn dashed, with a "?"
step 1: app, app > cache "The app always asks the cache first."
step 2: cache > db       "Only an empty cache wakes the database."
```

What moves is the arrow, not a thing: `sea > land : cool wind`. Things are what stays, sends or receives.

After `|` comes where you know it from. Leave out what the question does not need: with more than about nine things, look for a second diagram. A process that has to be complete, such as a chart you redraw, may have more: keep every step and make one main way through them. Words on an arrow say what passes or on which condition ("₹120", "if paid"); a plain order gets an arrow without words, never "next" on each. Steps are optional; take the `#` away from the step lines you use. More: [references/diagram_facts.md](references/diagram_facts.md), also for Mermaid files.

### 3. Form and picture

Ask what the thing **does**, not what it is called: it flows, returns, talks back and forth, branches, changes state, contains, stacks, or sits in a real place. Then write three pictures from the subject's own world that behave the same way, one line each, and take the one that still says something with its words removed. Boxes with arrows are one answer, not the starting point. [references/diagram_forms.md](references/diagram_forms.md) helps when the first idea is a row of boxes.

Decide the look in one line before any CSS: which real thing it is borrowed from, and the ground colour. Write both in the `.facts` file, where `picture`, `ground` and `type` wait for you behind a `#`, which stays there. Left undecided, the ground becomes cream or navy, and the check stops you. A `brand/` folder in the project decides instead; read its `DESIGN.md`.

### 4. Build

**See the level first.** Open the finished piece nearest to your idea in `assets/diagram/examples/`, `.png` and `.html`. Take its ambition and technique, never its layout or colours. If you cannot see pictures, the `.html` alone still shows how much is drawn.

Give each thing a name tag and let lines find it:

```html
<div data-is="app" style="left:120px;top:400px">…anything you like…</div>
<svg …><g data-is="cache">…any drawing…</g></svg>
<i data-link="app > cache" data-say="asks first"></i>
<p data-caption></p>                                   <!-- shows the sentence of each step -->
```

**Two ways to place, choose one.** A real place or object: draw it as one large SVG scene and tag its parts. Anything else: put the things in `data-arrange` with the room below the title, which leaves space for the words. Placing boxes by hand is where small faults come from.

```html
<div data-arrange="right" style="position:absolute;left:80px;top:220px;width:1760px;height:700px">…things…</div>
```

`down`, `ring`, `hub` and `lanes` work too, and `data-nudge` moves one thing. **A flowchart with branches** is clearest by hand: the normal way in one straight column (or row) of equal boxes at equal steps, each branch in a second column at the height of its question, ends at the bottom. Give both columns one `left` and one `width`, and 130 px between them for the words. `dg.py suggest NAME.facts` compares them.

A line starts and ends at the drawn edge, goes round things, and follows when you move one. Colour is `color`, thickness is `stroke-width`.

What decides most results:

- **Draw the things.** A phone, a pot, a cloud, a shelf. `dg.py things` lists 31 ready objects to recolour and fill; `dg.py icons WORD` finds 1,512 icons. A box with a word is right only when the thing has no shape of its own.
- **Go big.** The drawing fills the canvas. Names at 40 px or more, words on lines 36 px or more, on a 1920 px wide page; on `a4` 30 and 26 px.
- **One thing is the hero.** Larger, brighter or in the middle: the answer to the question.
- **Leave lanes.** Keep about 200 px between things that a line with words connects.
- **Two or three words on a line.** The rest goes in the step sentence.

| When | Read |
|---|---|
| A line bends badly, crosses, or needs another style; labels; loops | [references/diagram_lines.md](references/diagram_lines.md) |
| You choose colour, type and surface | [references/diagram_look.md](references/diagram_look.md) |
| You draw an object, place or cutaway | [references/diagram_drawing.md](references/diagram_drawing.md) |
| Step by step, focus, moving dots, into the `slides` flow | [references/diagram_steps.md](references/diagram_steps.md) |
| Any other `data-*` tag | [references/diagram_toolkit.md](references/diagram_toolkit.md) |
| The decisions behind the six examples | [references/diagram_examples.md](references/diagram_examples.md) |

### 5. Check and fix

```bash
python3 SKILL/scripts/diagram/dg.py make NAME.html          # NAME.final.html + NAME.png + one PNG per step + report
python3 SKILL/scripts/diagram/dg.py make NAME.html --map    # also prints the layout as text, for models without vision
```

- **Errors** are faults a reader would trip over: a missing or reversed arrow, a line through a word, text too small. Fix them all. If one is on purpose, add the matching `data-ok` to that element; the message names it. If the drawing is right and the list is wrong, correct the list only when you have a source.
- **Notes** are questions. Answer them with your eyes.
- **Then look at the PNG,** and with steps at `_work/NAME/steps.png`: all steps in one picture. Does each step show one new thing, and does its label come with it? The report cannot see an ugly drawing or a wrong idea.

No browser? `python3 SKILL/scripts/shared/browser_setup.py --check` says what is missing; with the user's yes, the same command without `--check` installs one into the project (about 100 MB). `IMAGE_BROWSER=/path/to/chrome` points to another one. Still none: `make` says NOT CHECKED YET and writes `_work/NAME/check.html`. Open it with any browser tool, read `window.igReport`, take a screenshot. With no browser tool either, deliver the HTML and say nobody has seen it.

Ask of the picture:

1. Can a stranger answer the question from it, starting where the eye lands first?
2. Follow each arrow aloud: "app asks cache". Is every sentence true?
3. Would the picture hint at the subject without its words?
4. Would this layout and look suit another topic unchanged? Then return to step 3.
5. What could go without loss? Take it out.

Fix the weakest answer first, one small change at a time, and keep a copy of the last good version. Two or three small faults mean the layout is nearly right: shorten a label, switch its side (`data-say-side`), or `data-nudge` one thing. Do not swap `data-arrange` for places by hand; that brings more faults than it cures. After three rounds with the same fault, change the approach: move the thing, cut a link, split the diagram.

### 6. Deliver

Give the PNG, `NAME.final.html` and any step pictures. Say in one or two lines what the picture shows. List what you assumed, left out, marked with `?`, or did not check.

**Then stop and wait for the user's yes.** Show the final files and ask whether this is the version they want. Your own judgement or silence is not a yes. Changes wanted: change the page and `make` again. Only after the yes:

```bash
python3 SKILL/scripts/diagram/dg.py clean NAME.html                       # removes _work/, keeps the final files, the page and its facts
python3 SKILL/scripts/diagram/dg.py clean NAME.html --drop OTHER.html     # also removes a version they did not choose; none wanted: clean --drop NAME.html
```

Helper scripts, crops or tests of your own still in `_work/`? Add `--all`. It refuses while something is unfinished or out of date, and says what to do. Tell the user in one line what was removed.

