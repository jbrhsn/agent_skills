# Logo designer

A logo identifies; it does not explain. It is good when somebody can describe it in one sentence, draw it roughly from memory, and recognise it at 16 pixels in one colour. You bring ideas and judgement; the scripts bring exact geometry, real letters, measuring and files.

**Two choices belong to the user: which concept (step 4), and the finished logo (step 5).** Show, recommend with a reason, and wait. Never choose for them.

| In the logo folder | What it is |
|---|---|
| `brief.md` | yours: brief, raw ideas, and the user's choices in `picked:` and `final:` |
| `source/` | copies of what the user gave, and traces of it |
| `concepts/03_name.py` | yours: one concept per file; variants are `03a_`, `03b_`, `03c_` |
| `concepts.png`, `proof_03b.png` | for the user. The smaller `.jpg` in `_work/` are for you |
| `final/` | the delivered files, only after the user's yes |

| Read | When |
|---|---|
| `references/logo_thinking.md` | step 2 and 3: judging the material, the brief, from words to ideas, which kind fits |
| `references/logo_logokit.md` | before the first concept file: every shape and setting |
| `references/logo_craft.md` | before drawing, and again when you judge your board |
| `references/logo_redesign.md` | only if there is an existing logo, a sketch or a picture to start from |
| `assets/logo/examples/examples.jpg` | look at it once: one name, eight kinds, the quality expected. The `.py` files beside it show how each was built; copy techniques, never the drawings |

Do not read the scripts.

## 1. Setup

```bash
python3 SKILL/scripts/studio.py setup --for logo      # SKILL is the image-studio folder; Windows: python instead of python3
```

If something is missing, tell the user the size it prints, then run it with `--install`. Run everything from the root of the repo. `$LOGO` is short for `assets/tools/venv/bin/python SKILL/scripts/logo/logo.py` (Windows: `assets\tools\venv\Scripts\python.exe`); write it out, because zsh does not split variables.

**Going on with work begun before:** `$LOGO next --dir DIR` first.

## 2. Material and brief

Read and look at everything the user gave. Then:

```bash
$LOGO start --dir DIR --name "The name exactly as it is written"
$LOGO audit FILE FILE --dir DIR             # only for logos and drawings the user gave, not for photos of a place
```

Fill in `brief.md` as `references/logo_thinking.md` shows. If the name, what it is, or whom it is for is missing, ask for it, in one message with at most four short questions. Anything else you decide yourself, write it down as an assumption, and tell the user with the first board. Never invent facts about the business, such as a founding year for an emblem.

## 3. Ideas

Write at least 20 raw ideas into `brief.md`, one line each, before drawing any. The first ten are what everybody draws. Then choose **eight concepts of at least five kinds**, such that no two share the same idea, typeface or colour. Include one that is safe, one that is brave, and one that is only the name in beautiful letters.

See the name in real letters before you choose a typeface; look at two or three classes, not all:

```bash
$LOGO fonts --text "Name" --class serif --dir DIR      # without --text: the list with their character
```

## 4. Eight concepts, then stop

Write them as `concepts/01_name.py` to `08_name.py`. Then:

```bash
$LOGO make --dir DIR
```

`FIX` lines must go. Correct each `CHECK`, or have a reason. Look at `_work/concepts.jpg` and judge as `references/logo_craft.md` shows. **The first version is never the last: plan on two or three rounds** in which you redraw the weakest, and throw away a concept that does not work instead of repairing it. `make --only 03,05` draws a few of them larger.

Give the user `concepts.png`. For each concept one line: the idea, and what it is good or weak at. Recommend one or two with a reason that comes from the brief. **Wait for their choice.** They may join two concepts, or like none: then ask what is missing, write it into the brief, and draw new ones with new numbers.

## 5. Three variants, then stop

Write the choice into `picked:` in `brief.md`. Draw three variants as `03a_`, `03b_`, `03c_`, copied from the concept file. Each answers a different question, for example heavier or lighter, another typeface or case, another proportion of mark and word, a calmer or a bolder palette. What the user asked to change is in all three.

```bash
$LOGO make --only 03 --dir DIR          # the original beside its variants
$LOGO proof 03b --dir DIR               # in all forms, in use, and at 16 px; one for each variant you would recommend
```

Look at the proof: `references/logo_craft.md` has the list. Give the user the board and the proof, recommend one, and **wait for their yes** or for changes. Make all changes together, and show again.

## 6. Final files

Write `final: 03b` into `brief.md`, only after the user said it. Then `$LOGO export 03b --dir DIR`. It writes SVG, PDF and PNG of every form in colour, on dark, black and white, profile picture, app icon, favicon, `overview.png` and `brand.md`. Then it removes `_work/`, the boards and the proofs, which are no longer needed; the brief, `source/` and all concept files stay for later changes.

Tell the user which three files they need first: the SVG for the website, the profile picture, the favicon. Say plainly that nobody checked the logo against registered trade marks, and that a reverse image search and a search in the trade mark register come before business use.

## Rules

- **Never copy.** Do not redraw a known brand, its letters or its colours with its shape, also not when asked for "like Nike"; take the quality that the user likes in it (one stroke, confidence) and find an own form. If a concept reminds you of an existing logo, drop it and say so.
- An existing logo is changed only if the user says it is theirs. A logo that imitates another brand to pass for it is refused.
- Form before colour: a concept that does not work in black does not work.
- Flat shapes. A gradient only if the brand lives on screens, and never to hold the idea together. No shadows, bevels or glows.
- At most two colours, and black or white.
- Pictures from image generators are no logos; if the user has one, treat it as a sketch (`references/logo_redesign.md`).
- Files of the user in `source/` are copies. Originals are never changed.

## Changes

| Wanted | Do |
|---|---|
| other colours only | `palette()` in the concept file, `proof` |
| a tagline, another arrangement | `tagline()`, `lockup()`, `proof` |
| a mark for an extra language | a variant with the name in that script; the typefaces for Malayalam, Tamil, Hindi and Arabic are in `fonts` |
| the user's own typeface | the `.ttf` or `.otf` in `source/`, then `font="source/Name.ttf"`; ask whether its licence covers a logo |
| a change after the export | change the concept file, `proof`, the user's yes, `export`; the earlier files stay in `final_old_1/` |
