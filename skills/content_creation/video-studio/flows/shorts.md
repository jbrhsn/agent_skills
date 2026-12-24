# Shorts from a long video

A clip works when a stranger understands it, wants to know how it ends, gets the answer, and knows whom to send it to. Choosing the right moment matters more than the editing. The scripts listen, measure, cut and reframe; you choose the moments and what is added.

**Four approvals belong to the user: the ideas (step 4), the storyboards (step 6), the clips and the draft of each film (step 7).** Approve only what the user said yes to in this conversation. The long video is only ever read.

The films are built by the storyboard and render flows; sounds that are missing come from the sounds flow.

| In `shorts/`, beside the video | What it is |
|---|---|
| `transcript.md` | every word with a number, and what the picture shows |
| `ideas.md`, `ideas.html` | yours, and the page made from it for the user, one tab per idea |
| `01_short_title/` ... | one folder per approved idea: `voice.wav`, `spoken.md`, `storyboard/`, `production/` |
| `storyboards.html` | the storyboards for the user, one tab per clip |
| `finished/` | the films, subtitles and `posts.md` |

## 1. Setup

Run `bash SKILL/scripts/setup.sh --check --for shorts` as SKILL.md, section 2, shows.

**Going on with work begun before:** `assets/tools/venv/bin/python SKILL/scripts/shorts.py next --dir SHORTS_FOLDER` first. It says where every idea stands and what comes next.

## 2. Listen

```bash
assets/tools/venv/bin/python SKILL/scripts/shorts.py start --video FOLDER/talk.mp4 --language English
```

About 2 to 3 minutes for 20 minutes of video, once. **Ask the user**, in one message, what the video does not answer:

- Is the video theirs? If not, whose permission do they have? (Goes into `rights:`; without an answer write "not confirmed" and go on to the ideas, but publish nothing.) For other people's videos also say: captions and a crop alone count as unoriginal on Instagram and TikTok and may not earn on YouTube, so the clip needs something of the user's own, such as their comment or drawings that explain.
- Who should watch the clips, and is there music or a colour of their channel to use?

Pass on `CHECK` lines, above all a low resolution: a face from a 480 or 720 line video is soft when it fills an upright frame, and only the original file helps.

## 3. Choose the moments

Read `references/shorts_moments.md`, then the whole `transcript.md`. For a video over an hour read it in parts and note candidates after each. Look at `_work/overview.jpg` once. List candidates generously, put them through the gate and the scores, and keep the best 3 to 10. If only two are good, offer two.

Then see what happens in the picture while the words are said, all candidates in one call:

```bash
assets/tools/venv/bin/python SKILL/scripts/shorts.py look --dir SHORTS_FOLDER 1480-1528 2722-2798
```

It prints two things you need for the table: **the pieces that can be cut cleanly**, with their word numbers (a row begins and ends with one of them, so nothing has to be counted), and **where a graphic lies**, as a finished `part ...` view. The sheet shows what the transcript cannot: a slide behind the words, a face in a corner, a gesture, graphics already drawn into the video. That decides the `view` of each row.

Write `ideas.md`:

```markdown
---
rights: the user's own video
audience: people who make short videos
accent: "#FFD60A"
---

## 1. Your brain eats dots

- headline: Why nobody understands your videos
- alternatives: One breath, too many words / Say half of it
- type: tip
- payoff: If you overload, the comprehension goes away.
- score: hook 2, emotion 1, payoff 2, share 2, fit 2
- send: an editor to the friend who talks in endless sentences
- why: a funny picture for a mistake every speaker makes
- look: the speaker fills the frame; for the last line a drawn head fills with dots and loses them
- key-words: Pac-Man, full, overload
- post: Why people stop listening halfway through your sentence

| words | view | on screen | sound |
|---|---|---|---|
| 1480-1501 | auto | the headline above the eyes | - |
| 1502-1521 | auto | the game in his own video runs behind him | thud on "full" |
| 1522-1528 | auto | a drawn head takes the whole frame, fills with yellow dots, then they drop out | tap, swish |
```

| Field | What to write |
|---|---|
| `headline`, `alternatives` | what stands on screen first; two or three others, with ` / ` between them |
| `type` | opinion, story, confession, surprise, tip, humour, tension, demonstration |
| `payoff` | the line that pays off, **quoted word for word** from the cut |
| `score` | the five points of `references/shorts_moments.md`, 0 to 2 each |
| `send` | who sends it to whom, and why |
| `why` | why a stranger stops scrolling |
| `look` | in one sentence, what is drawn or added |
| `key-words` | spoken words to lift in the captions, with commas |
| `post` | the title or first line of the post; `caption` is a longer text under it, if wanted |
| `accent` (settings) | a colour of the user's channel; leave the line out if there is none |
| `context`, `risk`, `fix` | only if needed: what a stranger must be told, what the cut could distort, words heard wrongly |

- **words**: numbers from `transcript.md`, in the order of the clip. A row is one thought of 2 to 6 seconds, because it becomes a beat of the storyboard: one or two of the pieces `look` printed. A piece longer than 6 seconds becomes two rows that follow each other without a gap; those may meet at any word. Leave out what does not help: `310-324, 330-341`. `+0.3s` keeps more of the pause after it, if there is one; most rows need none. Longer pauses are cut to 0.2 s (`pause:` in an idea or in the settings changes that).
- **view**: what fills the upright frame.

| view | shows | for |
|---|---|---|
| `auto` | the speaker's face, or the whole picture where there is no face; with several people the one who speaks | nearly always |
| `face`, `face B`, `face 1.15` | the largest face, the second from the left, closer | a reaction, a stronger line |
| `part 38 5 60 60` | this part (x y width height in % of the source), as large as it fits into the width and 39% of the height, so a tall, narrow part comes out small: use `point` for that | a slide or graphic: take the numbers `look` prints, or less, if only half of it is spoken about |
| `whole` | the whole wide picture, only a third of the frame high | rarely: when nothing may be missing |
| `point 60 40 1.2` | fills the frame round a point | a product, a hand, two people close together |
| `stack: face / whole` | two of them (`face`, `part`, `point`, `whole`), one over the other | a slide and the speaker beside it, two speakers far apart |

**Choosing the view.** A face that fills the frame beats a complete small picture between dark bars.

- Something moves or is written **behind or beside** the speaker: stay with `auto`. If the crop cuts words in half, use `face 1.2` to lose them, up to 1.4 if the source is sharp enough (closer is softer), and plan your own words or a drawing instead.
- **Slide with the speaker in a corner:** `stack: part ... / part ...`, slide above, speaker below. Small text on a slide cannot be read on a phone: show it for a few seconds at most, then the face, and plan a drawing of your own for what it says.
- **Full-screen graphic with no speaker:** the `part` from `look`. If it stands still for more than about 6 seconds, plan drawings in its place.

- **headline**: it adds to the first words instead of repeating them. **on screen** and **sound**: one line each, a plan and not yet a design.
- **fix**: words heard wrongly, `- fix: 2130 = slop; 3823-3824 = with`; nothing after `=` removes a word from the captions. The captions show these words, so names and terms must be right.

## 4. The ideas page, then stop

```bash
assets/tools/venv/bin/python SKILL/scripts/shorts.py ideas --dir SHORTS_FOLDER --text
```

It makes a rough vertical cut of each idea, listens to it again, and prints the final words. Read them as a stranger would. `CHECK` lines: solve them, or have a reason and tell the user. The usual ones:

- *no pause at word ...*, *starts inside a sentence*, *still sounding*: always fix these. The message names the nearest pauses. "So", "now" or "and" at the start may go if a pause follows them.
- *words that can turn the meaning*: the whole sentence that was cut out stands there. If the kept words mean something else without it, keep it.
- *heard differently*: decide from the sense. A name or number: `fix` it. A word at the edge of a cut: move the cut. Otherwise nothing.
- *another picture shows for only 0.1s*: move the start or end of the row by a word. If that would cut the sentence, leave it and tell the user.
- *a picture fills only a third*, *lasts ... split it*: change the `view` or the rows. Two rows that follow each other without a gap may meet at any word.

Look at the sheets it names. The picture marked FIRST is what a feed shows: closed eyes, an empty slide or a dark graphic there cost the clip; begin with other words or another `view`, or plan a drawing or a face for the first second. Then: is the speaker whole and centred, can a slide be read, is a graphic of the source cut in half? Change the `view` and run it again; only changed ideas are made again.

Give the user `ideas.html`: a tab for each idea with the playing rough cut, the headline choices, the rough storyboard and what was left out. Say in one line each which you would post first and why. **You cannot hear; they must watch and listen. Wait for their answer.** They can answer in any words or paste the message the page makes:

- "Approve ideas 1, 3" → `assets/tools/venv/bin/python SKILL/scripts/shorts.py approve --dir SHORTS_FOLDER ideas 1,3`
- "Leave out 4" → `assets/tools/venv/bin/python SKILL/scripts/shorts.py drop --dir SHORTS_FOLDER 4`
- "Change idea 2: ..." → `assets/tools/venv/bin/python SKILL/scripts/shorts.py change --dir SHORTS_FOLDER 2 "their words"`, change `ideas.md`, run `ideas`, show it again. "Approve with this change" is a yes to the change: make it, run `ideas`, approve.

## 5. The storyboards

```bash
assets/tools/venv/bin/python SKILL/scripts/shorts.py make --dir SHORTS_FOLDER
```

It cuts the approved ideas in full size and writes a `storyboard.md` for each: settings, one beat per row, the exact words, the footage, the headline. Read `references/shorts_storyboard.md` and finish them: what is added to each beat, on which word, with which sound. Fill every `TODO`. Draw the pictures it needs. Do the first clip completely and run `board` on it before the others, so that a mistake is made once. Then:

```bash
assets/tools/venv/bin/python SKILL/scripts/shorts.py board --dir SHORTS_FOLDER            # or: board --dir SHORTS_FOLDER 1
```

It runs the storyboard flow's `build`, prepares the footage of every beat and makes one finished picture of each. Solve `FIX` and `CHECK` lines, and look at the sheets: nothing over the face, nothing cut off, captions readable, neighbouring beats different.

## 6. The storyboards page, then stop

Give the user `storyboards.html` and ask about the look, the drawings and the words on screen. **Wait for their answer.** After a yes: `assets/tools/venv/bin/python SKILL/scripts/shorts.py approve --dir SHORTS_FOLDER storyboards 1,3`. Changes: `change`, then the clip's `storyboard.md`, then `board`.

## 7. Production

Follow the render flow from its step 3 for each clip, with `--dir SHORTS_FOLDER/01_short_title/production`. A clip is short, so its sample is the whole clip: `clips --sample 1-6` for six beats. **Make one clip first**, and ask the user about captions, motion and sound; those answers go into the other storyboards before they are rendered. Then `film` and `final`, with that flow's approvals. After each clip, tell the user what only they can judge: voice, sound level, pace.

A change goes to its source, never to the clip:

| Wanted | Change | Then |
|---|---|---|
| other words, another start or end, another crop | `ideas.md` | `ideas`, approval, `make`, the `voiceover` lines of `storyboard.md` from `spoken.md`, `board`, `clips` |
| drawings, words on screen, zooms, sounds, captions | the clip's `storyboard.md` | `board`, `clips` |

After a change of the storyboard always run `board`, not only `build`: it also prepares the footage.

## 8. Hand over

`assets/tools/venv/bin/python SKILL/scripts/shorts.py finish --dir SHORTS_FOLDER` collects the films, subtitles and post texts. Tell the user the length of each, which to post first, and: link the full video from the post, check that music is allowed on each platform, say it inside the clip if it is paid for. Never promise views. When they have numbers after about a week, compare the clips with each other: see "Reading the results" in `references/shorts_moments.md`.

`assets/tools/venv/bin/python SKILL/scripts/shorts.py clean --dir SHORTS_FOLDER` lists work files that can be made again; `--yes` only after the user agreed.
