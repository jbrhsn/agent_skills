# Carousel for LinkedIn and Instagram

One thought per slide, and each slide makes the next one worth a swipe. The cover decides whether anybody starts. You write the words and choose the pictures; the script places everything, draws it, and checks it.

**Two approvals belong to the user: the cover with the words (step 3), and the finished slides (step 5).** Words are free to change before the pictures are drawn.

| In `carousel/`, inside the folder you name with `--dir` | What it is |
|---|---|
| `slides.md` | yours: settings, covers, slides. The only file you edit for the slides |
| `preview.jpg` | for you and the user: covers, also as small as in the profile, and all slides |
| `instagram/slide_01.jpg` ... | the result for Instagram, 1080x1350, ready to upload |
| `linkedin/carousel.pdf` | the result for LinkedIn, uploaded there as a document |
| `post.md` | yours: the text for each platform, descriptions |
| `pictures/` | the pictures you draw, and those the user gave |
| `_work/` | the script's own; never edit it |

Do not read the scripts; this page and `references/carousel_writing.md` are enough.

**One set of slides serves both platforms.** The texts beside them differ, and single slides may (`references/carousel_writing.md`).

## 1. Setup

```bash
python3 SKILL/scripts/studio.py setup --for carousel      # SKILL is the image-studio folder; Windows: python instead of python3
```

If something is missing, tell the user the size it prints, then run it with `--install`. Run everything from the repo's root. `$CAR` is short for `assets/tools/venv/bin/python SKILL/scripts/carousel/carousel.py` (Windows: `assets\tools\venv\Scripts\python.exe`); write it out, because zsh does not split variables.

**Going on with a carousel begun before:** `$CAR next --dir DIR` first.

## 2. Platform, source and look

- **Platform:** LinkedIn, Instagram or both, as the user said. If they did not say, ask, in the same message as other questions; do not guess.
- **Source:** the user's article, script, notes or transcript. Read it whole. With only a topic, ask the user in one message for what they did, what went wrong, and what they think; three or four short questions. Never invent an experience, a number or a quote. A sentence of the source that is wrong stays off the slides, and you tell the user.
- **Look:** `brand/` of the project, which `start` finds by itself; or the user's kit (`--kit NAME`, saved in `assets/kits/`); else recommend `whiteboard` and name `paper` and `editorial` as the others.

```bash
$CAR start --dir DIR --title "Why reading beats another course" --for linkedin instagram --source draft.md --look whiteboard --handle @name
```

`DIR` is the folder of the project, in which the article lies; `carousel/` is made inside it. For a kit write `--kit NAME` instead of `--look`; for the project's brand write neither. `--for` takes one platform or both; it can be changed later at `for:` in the settings. `--title` is a name for you; it stands on no slide. `--source` takes one or more files, seen from `DIR` (`draft.md` for `DIR/draft.md`); numbers on the slides are checked against them. Without a handle leave `--handle` out; do not make one up. If the name differs on LinkedIn, add `handle-linkedin: Full Name` to the settings. With a kit, `backdrop:` in the settings puts its ground behind every slide (`none` turns it off), and `start` names the folder of its pictures. Their names say little: list the folder, look at the few that could fit, and copy those into `pictures/` instead of drawing the same thing again.

## 3. Words and three covers, then stop

Read `references/carousel_writing.md`. Write **three covers** with different ideas and **the words of all slides** into `slides.md`. The covers need their pictures now; the slides may still be words only, but ready-made pictures (charts, chat, figure) can go in at once.

```bash
$CAR make --dir DIR
```

It takes a few seconds. `FIX` lines must go; finished slides are not written before, and any finished file in the folder is then from an earlier run. Correct each `CHECK` line, or have a reason and tell the user. Look at `preview.jpg` and judge as a stranger:

- Which cover would stop you, at the small size (the profile on Instagram)? Does it raise a question the slides answer?
- Read only the headlines, in order. Do they tell the whole thing by themselves?
- Does any slide say what the one before said? Take it out.

Fix, `make` again, then give the user `preview.jpg`, recommend a cover with a reason, and **wait for their answer**: a cover, and changes to the words.

## 4. The pictures

Write the choice into the settings, `cover: B` instead of `cover: none`; the other covers stay in the file, and a drawing of theirs may be used on a slide it fits. Then give a picture to every slide on which something can be shown: a ready-made kind first, else an SVG of your own ("Pictures" in `references/carousel_writing.md`). The same figure in the same pose stands on one slide only, the cover included. A slide whose sentence is the point may stay words only, two or three at most, not two in a row, and not the last one, which people see when they decide to save or send it. Run `make`. It now also writes the slides.

Look at `preview.jpg`; open a single slide only if the preview raises a doubt. Cover the words with your hand: does each picture still say what its headline says, or only name its subject (a wallet for "spend", a map for "course")? Do two slides show nearly the same picture? Are drawings one family: same line width, same colours? Does anything touch or get cut off?

## 5. The post, then stop

Write `post.md` as `references/carousel_writing.md` shows and run `make` once more; it checks it. Give the user `preview.jpg` and the text for each platform, and **wait for their yes** or the slides to change. Collect all changes, make them together.

Then hand over, for each platform it was made for, and any credit for pictures that are not yours. 

| Platform | To post it |
|---|---|
| Instagram | the pictures in `instagram/` in the order of their numbers, the caption, the descriptions for "Alt text" under the advanced settings |
| LinkedIn | `linkedin/carousel.pdf` as a document (not as a picture), its title, the post text. The words in the PDF are pictures, so the post text must say the point too |

Say what you could not judge: whether people will stop for it. Never promise reach. Posting is theirs.

**Clean up, only after their yes:** `$CAR clean --dir DIR`. It removes the preview and the working files, and keeps the finished files, `slides.md`, `post.md` and `pictures/`, from which every later change can be made.

## Changes

| Wanted | Do |
|---|---|
| other words, another order, a slide more or less | `slides.md`, keep the numbers in order, `make` |
| another cover | `cover: C`, `make` |
| colours, fonts | the settings at the top of `slides.md`, `make` |
| a drawing | its SVG in `pictures/`, `make` |
| the other platform as well | `for: linkedin, instagram` in the settings, its texts in `post.md`, `make` |
| the same post in another language | a new folder with the translated `slides.md`, after the user approved the translation. For Malayalam, Tamil and Hindi set `font-display` and `font-body` to `Noto Sans Malayalam`, `Noto Sans Tamil` or `Noto Sans Devanagari` |
