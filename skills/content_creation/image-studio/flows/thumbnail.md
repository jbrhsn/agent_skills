# Thumbnail designer

A thumbnail has one job: a person who scrolls past sees one thing, wants to know one more thing, and the video answers it. The idea decides, not the decoration: large comparisons find faces, bright colours and contrast almost equally often on a channel's hits and on its ordinary videos. So spend your effort on **what is seen**, and let the scripts take care of placing and measuring.

**Two choices belong to the user: which option (step 5), and the yes to the finished one (step 6).** Show, recommend with a reason, and wait.

| In `thumbnail/`, inside the folder you name with `--dir` | What it is |
|---|---|
| `brief.md` | yours: title, colours, typefaces, promise, ideas |
| `concepts/a_name.html` | yours: one file for each option; variants of A are `a2_`, `a3_` |
| `pictures/` | photos, cut-outs, drawings; brought in with `pic` and `find` |
| `source/` | script, transcript, notes. Numbers in the thumbnail are checked against them |
| `preview.jpg` | for you and the user |
| `thumbnail.jpg` | the result, 3840x2160 (Short: 2160x3840) |

| Read | When |
|---|---|
| `references/thumbnail_ideas.md` | before step 3: what makes outliers, where ideas come from, words, layouts, mistakes |
| `references/thumbnail_drawing.md` | before the first concept file: how to place words, people and things |
| `references/thumbnail_formats.md` with `assets/thumbnail/formats/formats.jpg` | in step 4: sixteen ways to arrange the picture, when each fits, a file to start from, and what the look of a channel does. The wooden mannequin in it is the place of the user or another person |
| `assets/thumbnail/examples/examples.jpg` | look at it once: six kinds of idea. The `.html` files beside it show how each is built; copy techniques, never the pictures |

Do not read the scripts.

## 1. Setup

```bash
python3 SKILL/scripts/thumbnail/setup.py --check      # SKILL is the image-studio folder; Windows: python instead of python3
```

Add `--with photos`, which cuts people and objects out of pictures, unless you are sure not to need it, and `--with video` if there is a video file. If something is missing, tell the user the size it prints, then run it without `--check`. Run everything from the root of the repo. `$THUMB` is short for `assets/tools/venv/bin/python SKILL/scripts/thumbnail/thumb.py` (Windows: `assets\tools\venv\Scripts\python.exe`); write it out, because zsh does not split variables.

**Going on with work begun before:** `$THUMB next --dir DIR` first.

## 2. Material

```bash
$THUMB start --dir DIR --title "The title it will stand above" --source script.md --length 12:40
```

Paths are seen from the folder you are in. Leave out what you do not have, the title too; everything can be changed later in `brief.md`. An estimated length is fine; without one the preview shows 10:00. `--name "Notion"` if viewers search for a tool, game or product by name (`references/thumbnail_formats.md`). `--frame vertical` for a Short, whose length is not shown and need not be given. For the look: `--kit NAME` (saved in `assets/kits/`; only one the user named or that is clearly theirs), or `--like DIR` for the colours and typefaces of an earlier thumbnail; otherwise replace the stand-in colours in `brief.md` yourself, from what the user gave (channel picture, banner, logo, earlier thumbnails): `ground` behind everything, `ink` for words, one `accent`, `alarm` for what is wrong, `display` the typeface of the words, `body` of small things. If they have no look, wait for the study (step 3) and take a set from `references/thumbnail_drawing.md` with a ground that few there have: most are dark or colourful photos, so a plain light one stands out, and the reverse. If the user has only one or two colours, `ink` is white or nearly black, whichever is read on it; take the `accent` from their pictures, or a lively neighbour of one of them, and tell the user; `accent` equal to `ink` makes `<b>` invisible. For a white channel take a ground a little off white, such as `#F6F4EF`.

| The user gave | Do |
|---|---|
| an idea or a title | after `start`, write what they said into `DIR/thumbnail/source/idea.md`, so that its numbers count as known |
| a script, transcript or notes | `--source`; read it whole. Tell the user what contradicts itself or the title |
| the finished video | `$THUMB watch --dir DIR --video FILE` (below) |
| the folder of a film | the title and notes for the picture from its upload text, the words from its script or transcript, colours and typefaces from its storyboard or style file: the thumbnail should look like the film it opens. For `watch` and `pic --at` take the camera's own file or the cut without graphics; from the finished film its captions would be in the picture |
| photos, a logo, screenshots | look at them; bring in what you will use with `pic` |
| an old thumbnail | look at it and say in one sentence what a stranger sees and wants to know. That is what must change |

**A video:** `watch` writes `source/transcript.txt` and `_work/overview.jpg`, its 30 most different pictures. Read the transcript first and note the moments that carry the video: the strongest claim, the turn, the proof, the result, anything odd. Then choose **the scene that a stranger would stop at**: a person doing the odd thing, the result, the thing itself. It is the first of your ideas; an icon, a clock or a word only comes in when the video has no such scene. Look closer at those moments, all in one command:

```bash
$THUMB look --dir DIR --at "1:02 1:30-1:40 7:15"       # single times and stretches, one sheet
$THUMB look --dir DIR --faces                          # only if a person is seen: their 24 best, most different expressions
```

A single time (`--at 1:04`) comes large with a % ruler, for `--crop`. What is written on the screen and not said (prices, names, claims) goes into `source/screen.md` with its time, so that its numbers count as known. Frames with captions burnt in: crop the captions away, find the same scene without them, or draw it. If `watch` cannot follow the language, ask the user for the script or the subtitles. If there are none, go by the title and by what is written and shown in the pictures, and tell the user that you did not understand the speech.

**Without a title** propose two or three short ones, and design for the one the user takes; if you must also ask for pictures (step 4), do both in one message; title and picture are one message in two halves. If they cannot answer, take the best one yourself, with no number they did not give, and say so. With a title that says everything already, say so and suggest one that leaves the picture something to do; the decision is theirs.

## 3. What works on this subject

```bash
$THUMB study --dir DIR "how a viewer would search" "the same in other words" --channel @theirchannel
```

It takes about half a minute, searches public YouTube pages and sends only these words. `_work/study.jpg` shows up to twelve videos with at least 3 times the usual views of their channel, each beside an ordinary video of the same channel; three of them later stand beside yours in the preview: name the three nearest to your subject by their numbers, `make --beside 12 4 7`. For a user with a small or new channel add `--small`: only channels with few usual views, whose hits do not rest on a known name (about a minute); leave it out again if it finds little on the subject. Leave `--channel` out if there is none; with it, `_work/own_channel.jpg` shows which of the user's own pictures worked. If more than half of the outliers are off the subject, search again with plainer words that name the thing itself, once (if that is worse, repeat the first search and go by the few that fit); off means that a viewer of your video would not click it.

Read `references/thumbnail_ideas.md` now. Then ask of the sheet: what do the left ones *show* that the ones beside them only *name*? Which picture does everybody here use already? Leave out songs, adverts and empty frames: their views did not come from the picture. Take over the principle, never the picture: copied formats mostly return ordinary results, and the layout, face or drawing of another channel is not yours. Differ from the crowd in one visible way.

## 4. Ideas, and what you need from the user

Fill in `brief.md`: viewer, promise, proof, and **at least ten ideas**, one line each: *The viewer sees [one subject] in [an unexpected state] and wants to know [one question].* Throw out every idea that needs an explanation, that the video does not deliver, or that repeats the title. Choose **three of different kinds** (`references/thumbnail_ideas.md`), and give each the format that asks its question best, three different ones (`references/thumbnail_formats.md`). Write down where in the video, the script or the user's own words each promise and number is kept; what has no place there is not shown.

Then judge honestly what would lift them. If a real picture would beat what you can make, **ask for it now, in one message**: the three ideas in one line each, and the exact things you need, each with a fallback. Ask only for what a chosen idea uses:

- **The person,** if the audience knows them or the idea needs a reaction, and the video has no sharp face of 200 px or more with a fitting expression. Ask precisely: "Two or three photos with the phone upright at eye level, window light from the side, plain wall, head to waist, looking at the camera: one calm, one doubtful, one while holding the letter. Same clothes as in the video."
- **The real object, screen or place:** a photo of it, alone, in good light; a screenshot at full size.
- **Channel picture, logo, colours,** if nothing shows their look.
- If the user has an image generator, offer a prompt for a scene you cannot make (`flows/prompt.md`), with empty space for the words and no text in it. Not for a real person's face.

**While a photo of a person is missing,** build the option with the `<mannequin>` in that place and pose: the user sees exactly which photo to take. Say so beside the option. If no photo will come, replace the mannequin by a thing; it never goes into the final file. The same for results the user made and you have not seen: draw them with `stand-in` on the tag, and ask for the real ones. A photo of a person belongs only in this video's folder, never into the skill or a kit.

If they have nothing, or nothing is needed, go on at once: free photos of things and places, frames of the video, or drawn pictures. Do not stop only to have ideas approved.

## 5. Three options, then stop

Bring in the pictures, all under `img_` or `logo_` names:

```bash
$THUMB pic --dir DIR --from me.jpg --as img_me_calm.png --cut        # --cut: the subject without its background
$THUMB pic --dir DIR --at 7:15.5 --as img_letter.png --crop "10 0 60 100"    # a sharp frame; crop: left, top, width, height in %
$THUMB find --dir DIR "hourglass" "empty chair"                      # free photos, up to three searches; name the thing itself: "frying pan", not "cast iron"
$THUMB find --dir DIR --get ID --as img_hourglass.png --cut        # cut-outs end in .png, whole photos in .jpg
```

`--light 1.3` brightens a badly lit picture; do it when `pic` says that the face is dark. 

**Real beats drawn.** Most outliers show a real thing. Give at least two of the three options a photo, from the user, the video or `find`, large enough to be the subject, unless the channel itself is drawn or nothing fitting exists; a mannequin or `stand-in` whose photo the user will send counts as one. If the photo sites are busy, do not wait for them: draw, and tell the user which photo would improve it. A thing that fills only a corner of its photo comes out small: crop to it, or choose a photo it fills. Open each cut-out once: what was removed is pink there. Never use a picture with a watermark, whatever licence is printed, or with a brand in sight that the video is not about. Unused pictures can stay; `export` sorts them out.

Read `references/thumbnail_drawing.md`, write `concepts/a_...html`, `b_...`, `c_...`, and run:

```bash
$THUMB make --dir DIR
```

`FIX` lines must go. Correct each `CHECK`, or have a reason and tell the user. Then look at `preview.jpg` and judge as a stranger, **the smallest pictures first**:

1. What is seen in the first half second? Is that the idea?
2. Which question does it raise, and does the title raise the same one or a second half of it?
3. Cover the words: is the picture still interesting? Cover the picture: are the words needed at all?
4. What can be taken away? Take it away and make the rest larger.
5. Beside the other videos in the row (a Short has none; compare with the study sheet): does the eye go to yours? Does it look like one of them?
6. In the grey copy: does the main thing still stand out? If only its colour did it, make it lighter or darker than its ground.
7. Is it made well: light from one side, nothing floating, no accidental gaps, words either clear of the main thing by 20 px or plainly overlapping it, never just touching, clean edges, letters on a thing inside its outline with room around them? Look at `_work/a.png` at full size once, for the option you will recommend.

Expect two or three rounds; the first version is never the best. If an option stays weak, drop the idea, not only the colour. Then show the user `preview.jpg` with a table (letter, what is seen, the question it raises, words), recommend one with a reason, name open `CHECK`s and what a better photo would improve, and **wait for their choice**. Collect all wishes and make them together: write variants of the chosen one as `a2_`, `a3_`, and show them with `make --only a2 a3`.

## 6. Final files

Only after the user's yes to a picture they have seen:

```bash
$THUMB export --dir DIR --pick a2 --test b c          # --test: up to two more for YouTube's own A/B test
```

It writes the files and cleans up: `_work/`, the preview and unused frames go; brief, concepts, pictures and source stay, so every later change can be made. Tell the user:

- where the file is, and any `CREDIT` line it printed, for the video description;
- with `--test`: in YouTube Studio on a computer, under the video's title or thumbnail, "A/B Testing" takes up to three; watch time decides, and it can take two weeks. Not for Shorts. Options that differ in idea teach something, two shades of blue do not;
- what you could not judge: whether people will click. Never promise views.

## Rules

- **The video keeps what the thumbnail promises.** No event, number, quote, result or person that is not in it. YouTube removes videos for misleading thumbnails.
- **Faces stay as they are.** Cutting out, light and background are fine; never change a real person's face, body, expression or age, and never put them into a place or beside people as if it were a photo of a real event.
- **Other people's clips** in the video (films, series, other creators) are not the user's to put on a thumbnail. Take the idea of such a moment and show it in another way. If you cannot tell whose footage it is, ask; until then use only what is clearly the user's: their screen, their face, their graphics.
- **Free photos are for things and places,** not for a stranger's face as the face of the video: the licence covers the photo, not the person. Look for a maker's name on the thing (a timer, a cup): `make` cannot see it; take another photo. Other known people only with a picture the user has the right to use, and never as if they recommended the video.
- **Logos** come from the user, the brand, or a frame of the video that is about them, unchanged. Do not redraw them. Pictures of other makers that the video shows are used only as the video uses them: as its examples, small, not as if they were the user's.
- Private things in frames and screenshots (names, addresses, keys, chats) are cropped or covered.

## Changes later

| Wanted | Do |
|---|---|
| other words, place, size | copy the concept to a new letter (`a3_`), change that, `make --only a3`, show, `export` after the yes |
| colours or typefaces | `brief.md`, `make` |
| the next video of the same channel | a new `--dir`, `start --like OLD_DIR` |
| a Short's cover too | a new `--dir`, `--frame vertical`; place everything anew, do not crop |
