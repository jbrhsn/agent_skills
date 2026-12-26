# Brand Kit

The outcome: a `brand/` folder. A viewer who sees two pieces on two very different topics says "same person", and never "same template".

Recognition comes from a few things repeated exactly. Everything else should move. So the kit sorts things into three levels:

| Level | What | Rule |
|---|---|---|
| **Fixed** | logo, one signature colour, headline font, one signature detail | the same in every piece |
| **Flexible** | second and third colour, text font, light or dark ground, texture | pick from the brand, vary freely |
| **Free** | picture, metaphor, layout, size, movement, topic colours | the brand never decides these |

You decide meaning and taste. The scripts do colour maths, readable pairs, colour-blind views, logo versions and checking.

## Four firm rules

1. **Never redraw or restyle a logo the user already has** unless they ask. Clean it and make versions.
2. **Measured is not decided.** Colours read from a picture or website are findings. Look at the original, then choose.
3. **Never overwrite the user's files.** Originals stay in `brand/logo/source`.
4. **Be honest.** You cannot check trademarks, and a simple mark is not a designer's symbol. Say so when a logo is new.

Everything else is a default with a reason. The user can break any rule by saying so.

## Workflow

In the commands, replace `SKILL` with the path of the image-studio folder, in which `SKILL.md` lies. Run scripts with `uv run` or `python3`, from the user's project folder.

**Going on with work begun before?** `python3 SKILL/scripts/brand/bk.py next` says where things stand. The final result is `brand/`; everything on the way (directions, logos from a website, check pages) lies in `_work/`. No browser? `python3 SKILL/scripts/shared/browser_setup.py --check` says what is missing; with the user's yes, the same command without `--check` installs one into the project (about 100 MB). `IMAGE_BROWSER=/path/to/chrome` points to another.

### 1. Find out what exists

Look in the project for a logo, earlier posts, a website address, a voice or style file. Ask at most three questions, and only what you cannot find: what is it about and for whom, how should a viewer feel, what must stay. No answer? Choose, say what you chose, go on.

| The user has | Do |
|---|---|
| Nothing | step 2 |
| A logo, picture or website | `bk.py measure FILE_OR_URL`, look at it yourself, then step 3 (step 2 only if the look is still open) |
| Colours only | step 2, with these colours in all three directions. The signature is the one that differs most from the grounds and carries white or dark text best; another colour they love becomes `secondary`, kept exactly |
| Colours and fonts | step 3 |
| A brand folder, and wants a change | "A change to a brand" below |
| A finished piece, and asks if it is on brand | "Is this on brand?" below |

### 2. Three directions, shown as pictures

People cannot choose from colour squares. Make the **same real post** in three different worlds. Read [references/brand_directions.md](references/brand_directions.md) here: it is the step that decides whether the brand has character. See the level first in `assets/brand/examples/compare.png`.

```bash
python3 SKILL/scripts/brand/bk.py start _work/brand-options/ticket --name "Night Bus" --about "Stories from the last bus home" \
    --colours "primary=#e0483e ground=#f0dfd2" --fonts "Big Shoulders 900, Archivo"
# write _work/brand-options/ticket/sample.html (1200x1200), do the same for two more, then
python3 SKILL/scripts/brand/bk.py compare _work/brand-options        # one page with all three, layout measured
```

With a logo that exists, `compare --same-logo`: all three directions keep it. **Stop here:** show the picture, name your favourite and why, and wait until the user picks or mixes. If nobody can answer, take your favourite and say so.

### 3. Write the brand file

`bk.py start brand --name … --colours … --fonts …` creates `brand/DESIGN.md`. Give the signature colour and the fonts; every other colour is suggested, readable, and marked so you can change it. For a chosen direction, copy its `DESIGN.md` and `signature.svg` to `brand/`.

Then replace each `[bracket]` in the text part. This is what other models will read, so be concrete: "the red of a bus stop button, once per piece, big", not "bold and modern".

- Colours, roles, grounds, charts: [references/brand_colour.md](references/brand_colour.md)
- Fonts, weights, Malayalam and other scripts: [references/brand_type.md](references/brand_type.md). `bk.py fonts` lists 17; `assets/brand/fonts.png` shows them.

### 4. The logo and the signature detail

```bash
python3 SKILL/scripts/brand/bk.py logo --mark mark.svg                 # your drawn mark + the name in the headline font
python3 SKILL/scripts/brand/bk.py logo --full theirs.svg --mark small.svg   # a logo that exists
python3 SKILL/scripts/brand/bk.py logo --full theirs.svg --dark theirs-dark.svg --avatar theirs-round.png   # they have their own versions
python3 SKILL/scripts/brand/bk.py logo --text "NIGHT|BUS" --spacing -0.02   # letters only
```

Every version for light, dark and one colour comes out, tested at 16, 32 and 64 px and in a circle. **Look at `brand/logo/proof.png`.** Drawing a mark that works: [references/brand_logo.md](references/brand_logo.md).

`brand/signature.svg` is one small drawn thing that returns in every piece: a ticket hole row, a chalk underline, a cut corner. It helps recognition most after the colour. Use `currentColor` and leave its ground empty.

### 5. Make and look

```bash
python3 SKILL/scripts/brand/bk.py make        # brand.css, brand.json, film-look.txt, brand.html
```

WRONG items are faults with the nearest value that works. Fix them all. NOTES are questions for your judgement. Then open `brand.html` and ask:

1. Cover the name. Would you still know it is this person?
2. Could this belong to any other channel unchanged? Then the signature colour and detail are too ordinary: back to step 2.
3. Does the logo still read at the size of a comment picture?

### 6. Prove it, then deliver

Make two small pieces on **very different topics** (not two queues: a queue and a mango) with `brand/brand.css`, put them in `brand/samples/`, and run `bk.py make` again: they appear in `brand.html`. Each has one large drawn picture from its own topic (inline SVG); a headline on a coloured ground proves nothing. Plan a free area for the text; nothing drawn may cross it. New topics and new layouts: never the direction's own post again. They must belong together and not look alike. If they look alike, too much is fixed.

```bash
python3 SKILL/scripts/brand/bk.py check PAGE.html PICTURE.png       # does a finished piece follow the brand? Also measures the layout of samples
```

```bash
python3 SKILL/scripts/brand/bk.py picture brand/samples/*.html brand/brand.html   # PNG in _work/check/: open and look at each
python3 SKILL/scripts/brand/bk.py picture HANDOUT.html --pdf                      # a true A4 PDF from a page with data-size="1240x1754"
```

Measured is not seen: look at both samples before you show them. Did the user name products (posts, a handout)? Then the samples are those, in the sizes of [references/brand_channels.md](references/brand_channels.md).

Give the user the folder, `brand.html` and `logo/proof.png`. Say in a few lines what stays the same, what is free, and anything guessed or unchecked. 

**Then stop and wait for the user's yes.** Your own judgement or silence is not a yes. Only after it: `python3 SKILL/scripts/brand/bk.py clean`. It removes `_work/` and the proof sheet and keeps the whole `brand/` folder. Helper files of your own still in `_work/`? Add `--all`. Tell the user in one line what was removed.

## A change to a brand

1. Before a new colour: `bk.py colours "#new" "#signature" "#ground"` shows where it is too faint. Say so when the user's wish costs something, and still do it.
2. Change the value in `DESIGN.md`, then search the text part for the old name, hex value and ratios ("mustard", "1.7:1"): `make` does not rewrite sentences.
3. `bk.py make`. Pages that link `brand.css` follow by themselves; in the samples search for the old hex value typed by hand.
4. `bk.py check` and `bk.py picture` for the samples and every piece the user named, look at them, and make their PDFs again. Show these, not the whole brand, and wait for the yes.

## Is this on brand?

Run `bk.py check` and `bk.py picture` on the piece, look at it, and compare it with `DESIGN.md` by eye: the script does not know the rules in sentences (where the detail sits, how often, which colour carries what), nor whether the drawing shows what the headline says. Answer yes or no first, then what breaks it, with fixed things before taste. The user asked for a judgement: do not change the piece, offer it.

How the other flows use the folder: [references/brand_connect.md](references/brand_connect.md). Picture sizes for each channel: [references/brand_channels.md](references/brand_channels.md).
