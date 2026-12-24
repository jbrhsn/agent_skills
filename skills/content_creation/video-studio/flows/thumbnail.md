# Video thumbnail

A thumbnail is read in under a second, at the width of a thumb, beside its title. So: one face or one object, at most four words, strong light against dark. The script measures, cuts out and renders; you choose the moment, the layout and the picture that makes somebody curious.

**The user always gets three options, A, B and C, side by side in `preview.jpg`, with your recommendation.** Also when they describe only one idea: that one is A, and you add two others. Fewer only if they ask for fewer.

`assets/tools/venv/bin/python SKILL/scripts/thumb.py next --dir VIDEO` prints where the thumbnails stand. The storyboard flow gives the format and the render flow draws the picture; their guides are not needed. In the video's folder:

| File | What it is |
|---|---|
| `thumbnail/storyboard/storyboard.md` | yours: one beat for each concept |
| `thumbnail/storyboard/assets/` | the pictures in it |
| `thumbnail/thumbnail_a.jpg`, `_b`, `_c` | the results, 3840x2160 (Short: 2160x3840), under 2 MB |
| `thumbnail/preview.jpg` | all of them large and small, for you and the user |

## 1. Setup

Run `bash SKILL/scripts/setup.sh --check --for thumbnail` as SKILL.md, section 2, shows.

## 2. The concepts

Look for them in this order: what the user says, `youtube_seo.md` in the video's folder ("Thumbnail concepts", and its picked title), then make up what is missing to three with `references/thumbnail_concepts.md`. They must differ in idea, not in colour. Read `references/thumbnail_concepts.md` now in any case: it has the layouts that work, the sizes and one whole example.

If the title is settled and the concepts in `youtube_seo.md` belong to another one, keep those that still add to it and replace the rest. Read the "Look" section of the film's `storyboard/storyboard.md` too: what never appears in the film does not appear here.

Nothing in the thumbnail may promise what the video does not show. Numbers, names and screens come from the video or the user. What the user keeps private in the film stays out here too.

```bash
assets/tools/venv/bin/python SKILL/scripts/thumb.py start --dir VIDEO --title "The title it will stand beside"      # add --frame vertical for a Short
```

It takes the colours and fonts of the film's storyboard and says where the film's pictures lie. Copy the ones you need; the thumbnail should look like the video it opens.

## 3. The face (skip it for a faceless video)

```bash
assets/tools/venv/bin/python SKILL/scripts/thumb.py faces --dir VIDEO                               # 24 moments of the whole footage
assets/tools/venv/bin/python SKILL/scripts/thumb.py faces --dir VIDEO --from 57 --to 60             # closer, around a good one
assets/tools/venv/bin/python SKILL/scripts/thumb.py cut --dir VIDEO --at 59.1 --as img_me_smile.png --rim "#4F7DFF"
```

Without `--video` it takes the cut footage of the edit flow. Otherwise name the camera's own file, never the finished film: its graphics would be in the picture.

Look at `_work/faces.jpg`. Choose open eyes looking into the camera and an expression that fits the concept: a smile, doubt, surprise. A mouth in the middle of a word looks odd as a still. If the whole footage has no fitting expression, say so and ask the user for a photo or a short clip of it; do not change a face.

`cut` takes the crispest picture within 0.07 s, brightens it a little and prints the box for standing right or left, and what the head and shoulders then cover, so you know where words fit. `--rim` puts a glow in the accent colour around the person, which separates them from a dark ground; leave it out on a bright or coloured one, where it looks like a sticker. Opened alone the file may look like a full colour area; judge it in the thumbnail. `--light 1.0` if the skin turns too bright.

## 4. Build, look, show

Write one beat for each concept into `storyboard.md` above `## Assets`, a row for each picture in the Assets table, and draw missing pictures as SVG with thick lines (at least 3% of their width). Then:

```bash
assets/tools/venv/bin/python SKILL/scripts/thumb.py make --dir VIDEO
```

It takes a few seconds. `FIX` lines stop it. `CHECK` lines are words that are too many, too small, too faint, on the face or under the running time, and a body that floats: solve each one. "Does not fit its box" is usually the height: a line needs a box at least 1.3 x its `size` high. The running time in the preview is the film's, or 0:00 without a film.

Look at `preview.jpg` and judge the **smallest** pictures first:

- What do you see in the first moment, and is it what the concept is about?
- Can every word be read and every icon be named? If not: fewer and bigger things.
- Does the title say the same as the words in the picture? Then change the words.
- Does anything collide, or look cut off by accident? Is one side empty?
- Do the concepts differ enough that a test between them teaches something?

Fix, run `make` again, and only then show the user `preview.jpg`, with a table of the three: letter, words, idea in one line. Recommend one with a reason. **Wait for their choice**; collect all changes and make them together.

## 5. Hand over

Give the path of the chosen JPG and say: upload it in YouTube Studio under the video's details; with "Test and compare" up to three can run against each other, and watch time decides. Say what you could not judge: whether people will click. If the channel has other videos, ask the user to look at the thumbnail beside them.
