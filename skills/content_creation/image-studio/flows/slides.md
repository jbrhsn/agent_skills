# Slide Studio

The outcome: one HTML page that the speaker plays like an instrument. They click, drag and explain; the screen recording is the video. A viewer sees ideas move, not bullet points appear.

You write ordinary HTML, CSS, SVG and JavaScript. There is no theme and no template. The stage handles steps, live values, camera, drawing pen, notes window and checking, so your effort goes into the idea and the picture.

## Four firm rules

1. **Never invent** a number, quote or source, and never change what the script claims. If the script looks wrong, keep it and tell the user. A wrong sum is never shown: the screen has the right number, the script file stays as it is, and the user hears about it first of all. Say which facts you added from general knowledge.
2. **What moves must be true.** A slider runs on the real relation (a formula, or the given data). If it is only a sketch, write "not to scale" on it.
3. **Never overwrite the user's files.**
4. **One file, offline.** No remote fonts, images or scripts.

Everything else is a default with a reason. When the subject gives you a better reason, break it.

## Workflow

`SKILL` is the folder of image-studio, in which `SKILL.md` lies. Run scripts with `uv run` or `python3`.

**Where things lie.** Work in a subfolder of the user's project named after the product, `slides/`. Beside the page lie only the page, its notes and the final files; everything on the way is in `_work/`, also your own crops and tests. **Going on with work begun before?** `python3 SKILL/scripts/slides/st.py next` says where things stand and what comes next.

### 1. Read the script, find the sentence

```bash
python3 SKILL/scripts/slides/st.py script SCRIPT.md     # numbers every spoken sentence
```

**Then calculate every number in the script yourself**, before you design, and write the formula into the plan: it also drives the slider. If it can be worked out in several ways (interest by month or by year), take the one that gives the script's own results and name it. Copy the script to `slides/` as `script.md`.

Only a topic? Write the spoken script first as a file: short sentences, a question at the start, one idea at a time. About 130 to 150 words are one minute, so a 60-second video has at most 150, and about 110 when the speaker drags things in silence between sentences (45 seconds: 80; 30 seconds: 50). Show it to the user and wait for their yes before you design: changing a sentence is cheap, changing a scene is not. Then write the one sentence the viewer should remember. Cut the script into 5 to 9 scenes (3 or 4 for a video under a minute) at the places where the *picture* must change. [references/slides_story.md](references/slides_story.md) shows how.

### 2. Decide what the speaker moves

This is the step that makes the page worth recording. For the one to three hardest ideas ask: **what is the cause, and what does the viewer see change when it changes?** The cause becomes a slider, knob, handle, button or draggable piece. The effect is a picture that changes, not only a number.

Read [references/slides_interactions.md](references/slides_interactions.md) here. It has ten patterns with code. Other scenes can be still; a big calm picture between two demos is good rhythm.

### 3. Decide the look

If the project has a `brand/` folder, `new` links it by itself; its `DESIGN.md` decides colours and typefaces, the subject the pictures. Else take colour, type and shape from the subject's own world: its materials, places, tools, printed matter. Write it in one line before any CSS, such as "Indian kitchen: turmeric, chilli red, banana leaf, steel". Left undecided, every topic turns into dark navy with one bright accent, rounded cards and small text. Change the ground colour, scale and position between scenes, so each one is a new place in the same world. [references/slides_style.md](references/slides_style.md) has type, colour and the habits that look machine-made. A brand from the user decides first.

### 4. See the level, then plan

Open `assets/slides/examples/pressure-cooker.html` and its `.png`. Take the ambition and technique, never the look or layout.

```bash
python3 SKILL/scripts/slides/st.py new NAME.html --script SCRIPT.md     # blank stage; wide, tall, square or WxH with --size
```

**A Short, Reel or TikTok:** `--size tall` and `data-keep="top 200 | bottom 380"`, because the app lays its title and buttons there; sliders and words stay above, and the right 130 px stay free of words too. Stack words, picture, slider from top to bottom, and let the picture take half the height. [references/slides_stage.md](references/slides_stage.md) says how to record it.

Fill in the PLAN comment: for each scene the claim, the zones, the main picture with three details that make it recognisable, what the speaker moves, the steps. Aim for a real demo in at least two scenes.

### 5. Build

```html
<section class="scene" id="air" data-lines="4-5 | 6 | 7" data-vars="p=1; boil=p => 1/(1/373.15 - .0002045*Math.log(p)) - 273.15"
         data-do="2: to('p', .33, 1500)" data-tip="Drag slowly to Everest, then click.">
  <h2>Air decides when water boils.</h2>
  <p data-step="1" data-text="fmt(boil(p)) + ' °C'"></p>          <!-- appears on click 1, follows p -->
  <div data-style="height: p*300 + 'px'"></div>
  <input type="range" min="0.3" max="2" data-var="p" aria-label="air pressure">
</section>
```

`data-lines` links script sentences to clicks: each `|` is one more click. `data-do` moves values on a click, so the scene also works if nobody touches the slider. All attributes and the free JavaScript side (`Stage.scene('id', s => …)`) are in [references/slides_stage.md](references/slides_stage.md).

Five things decide most results:

- **Zones first.** Before any drawing, give each scene a words zone and a picture zone in px, and write them in the plan ("words 90,80 760x400; picture 900,0 1020x1080"). Nothing crosses. A headline that wraps is the most common fault: `<h2 data-fit="760x320">` keeps it inside its box. A second headline replaces the first with `data-step="0-0"` on the old one and `data-step="1"` on the new one.
- **One huge picture per scene.** It fills half the screen or more and may run off an edge. A rounded box with a name in it is not a picture. `st.py things` lists 31 ready objects (person, phone, bank, tree, coin…) to enlarge, recolour and animate: `<g data-thing="phone" transform="translate(1450 1010) scale(1.5)" style="--t1:#3b1f14">`. Draw the topic's own object yourself: outline, light and shade, details only it has ([references/slides_drawing.md](references/slides_drawing.md)).
- **Few words.** The speaker says the sentences. The screen has a headline, a label, a number. Never paste script lines as paragraphs.
- **Big words.** Headlines 80 to 180 px, labels 36 px or more on a 1920 px stage. Many people watch on a phone. On a tall stage (1080x1920) headlines 90 to 170 px, labels 40 px or more.
- **Every click changes something visible.** Reveal, count, move, zoom, recolour, transform.

Charts, icons and arrows have short tags: [references/slides_toolkit.md](references/slides_toolkit.md).

Build two scenes first, run the check, then add the others. It is cheaper to fix a habit once. The error "script lines that no scene uses" is expected until the last scene is in.

### 6. Check and fix

```bash
python3 SKILL/scripts/slides/st.py make NAME.html           # NAME.final.html, _work/NAME/sheet.png (all scenes), report
python3 SKILL/scripts/slides/st.py make NAME.html --map     # also the layout as text, for models without vision
python3 SKILL/scripts/slides/st.py make NAME.html --shots   # a picture of every step, in _work/NAME/shots/
```

The check walks through every step, moves every control to both ends and measures the picture each time.

- **Errors** are faults a viewer would see. Fix them all. If one is deliberate, put `data-ok="overlap"` (or `contrast`, `clip`, `small`, `cover` for "is covered by", `edge` for "crosses the edge") on the words that the message names.
- **Notes** are questions. Decide with your eyes.
- **NOT CHECKED YET** means no browser could start. `python3 SKILL/scripts/shared/browser_setup.py --check` says what is missing; with the user's yes, the same command without `--check` installs one into the project (about 100 MB); `IMAGE_BROWSER=/path/to/chrome` points to another. Still none: open `_work/NAME/check.html` with any browser tool at the stage's size, wait for `window.igReport` and read it. With no browser tool either, deliver the page and say it was not seen.

Then look at the pictures and ask:

1. With the sound off, does each scene still say something about this topic?
2. Is there a moment where moving something makes the idea click?
3. Could this look belong to another topic unchanged? If yes, go back to step 3.
4. Is every drawn thing recognisable without its label, and is every arrow, level and order true?
5. Do any two scenes in a row look alike?

Fix the weakest answer first. A clean report on a dull page is not finished. After three rounds with the same fault, change the approach: simplify the drawing, cut words, move the block.

### 7. Deliver

Give `NAME.final.html`. Tell the user in a few lines: the sentence it teaches, what to drag and where, and these keys: click or → next, ← back, **N** notes window with the script, **F** full screen, **R** retake the scene, **D** pen, **S** spotlight, **Z** zoom, **H** all keys. Name anything added, missing or unchecked.

**Then stop and wait for the user's yes.** Show the final files and ask whether this is the version they want. Your own judgement or silence is not a yes. Changes wanted: change the page and `make` again. Only after the yes:

```bash
python3 SKILL/scripts/slides/st.py clean NAME.html                       # removes _work/, keeps the final page, the source and the script
python3 SKILL/scripts/slides/st.py clean NAME.html --drop OTHER.html     # also removes a version they did not choose; none wanted: clean --drop NAME.html
```

Helper scripts, crops or tests of your own still in `_work/`? Add `--all`. It refuses while something is unfinished or out of date, and says what to do. Tell the user in one line what was removed.

