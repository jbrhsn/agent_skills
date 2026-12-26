# Writing slides.md and post.md

## The cover

The cover shows a person the moment they know, or the thing they got wrong. At most 8 words in the headline and one picture. Three ideas that differ, from this list:

1. **A true moment** from the source: "I finished the course. I was clueless."
2. **The common belief turned round:** "Stop collecting courses"
3. **Two things side by side** that should not differ so much: 10 years / 1 week
4. **A number that surprises,** only if it stands in the source
5. **The promise,** plain: "What to do with a pile of courses"

Weak: the topic as a title ("Learning tips"), a question anybody can answer with no, "You won't believe", a cover that already gives the answer.

## The slides

Pick one shape and tell it in 6 to 9 slides after the cover. No slide is there to reach a number.

| Shape | Slides |
|---|---|
| Steps | the problem, one step per slide, the result |
| Mistakes | per slide: what people do, why it fails, what to do instead |
| Myth | what everyone believes, where it is right, what the evidence shows, what to do |
| Story | the moment it went wrong, what happened, what changed, the lesson |
| List | independent points; second best first, best last |
| Before and after | the two states, then what made the difference |

- **Slide 2 pays for the swipe:** it goes on from the cover at once. No introduction, no "in this post".
- **The headline is a whole thought,** at most about 10 words: "A course shows you what exists", not "Courses". The headlines alone must tell everything. If the cover is about one of several things, slide 2 says how the others belong to it.
- **The body adds** the reason, the example or the proof, in about 15 words. If it repeats the headline, leave it out.
- **The last slide** gives the one thing to do or to remember, and at most one request that fits: save it, send it to one kind of person, or answer one easy question. It must be understood alone ("which of these?" points at slides nobody sees any more) and is not a repetition of the two before. No list of requests, no thank-you slide. "Save this" fits Instagram, "repost" or a question to colleagues fits LinkedIn; for both, write one that fits both, or a slide of its own (below).
- Keep the user's own sentences where they work. Claims stay as strong as in the source, not stronger.
- People find a carousel weeks later: no "this week", "now" or "soon", here or in the caption, even if the source says so. "The design is done, the build comes next" stays true longer.

## The format

`start` wrote the settings. Below them, one heading and one table for each cover and slide. The table has five columns, always:

```markdown
## Cover A: Finished, and clueless

| layer | kind | content | box | style |
|---|---|---|---|---|
| kick | | Time management | | |
| head | | I finished the course. I was *clueless.* | | |
| pic | figure | shrug worried | 25 47 50 41 | |

## Slide 2: What happened

| layer | kind | content | box | style |
|---|---|---|---|---|
| kick | | What happened | | |
| head | | I knew every term and could use none | | |
| pic | chat | me: Time boxing?; ai: Heard of it.; me: How do I use it? | | size=3.4 |
| body | | Pomodoro, planning, one important task a day. All names, no practice. | | |
```

**Four layers place themselves; leave `kind`, `box` and `style` empty:**

| layer | what | length |
|---|---|---|
| `kick` | a small line above, optional: "Step 2", "What happened" | 1-4 words |
| `head` | the headline; its size is chosen for you, the same on all slides | cover 8 words, slide 10 |
| `pic` | one picture or ready-made kind | |
| `body` | the text below, sized for you, always smaller than the headline | 15-18 words with a picture, 30 without |

`*word*` puts a word in the signal colour, one place per slide. `<br>` breaks a line; use it only between two sentences of a body. No `|` inside a cell. Account name, page number and the arrow on the cover are added for you.

Any other layer has a name of your own, a `kind` (`text` for words) and its own `box`: `x y width height` in % of the slide from the top left. Keep to x 8-92 and y 8-89; below 90 stand name and number. Text styles, with `;` between them (`size=4; fill=ai`): `size` (% of the height; 3.4 or more, 2.8 at the very least), `fill` (a colour name from the settings), `align`, `font=display`, `weight`. Layers are listed back to front.

**A slide that is different on one platform:** write it once more with the platform in its heading, directly after the common one. It replaces that slide there; everything else is shared. Use it for the last slide, seldom for more:

```markdown
## Slide 8: Send it to someone who collects courses
...
## Slide 8 (linkedin): Which course did you never use?
...
```

The cover cannot differ. `handle-linkedin: Full Name` in the settings puts another name at the bottom there.

## Pictures

Ready-made kinds, in `kind`; the content follows this pattern:

| kind | content | good for |
|---|---|---|
| `bars` | `Before = 20% ink; After = 60% ai` | two to four amounts **of the same thing**; the word at the end is a colour name |
| `trend` | `Mon = 3; Tue = 5; Wed = 9` | how one thing changes |
| `chat` | `me: Hi?; ai: Hello` | a dialogue; at most three short messages, `size=3.4` |
| `figure` | a pose and a face: `think worried` | poses: stand, walk, wave, point, think, cheer, shrug, hold, sit, slump; faces: calm, happy, sad, worried, cross. It is tall and narrow: `box` `25 47 50 41` on a cover, `25 33 50 39` on a slide |
| `arrow` | what it connects | `dir=right` (also left, up, down, down-right ...), `bend=25` |
| `rect`, `circle`, `line` | a few words on what it is | `fill`, `stroke`, `radius` |

A chart shows only numbers from the source. Invented teaching examples carry the word "Example" in the kick.

**Your own drawing:** an SVG named `img_lower_case.svg` in `pictures/`, and that name, with `.svg`, as the content of `pic`. The default place is about 640 x 370 units, so use `viewBox="0 0 640 370"` and fill it. **Draw what happens, not what it is about.** "Spend less today, get more tomorrow" is two day boxes, one half empty and the next one fuller, not a wallet; "a course shows what exists" is a shelf of labelled boxes, all still closed, not a map. One object, or two that act on each other. Main lines 9-12 wide with round ends, borders of cards 5-7, no text inside, only the colours of the settings (a card or box is filled with a tone just beside `ground`, such as `ground-glow` if there is one); on a dark ground draw in the light ink colour. Draw all of one carousel in the same way. A picture that would fit any post says nothing: use words only.

Photos and screenshots come from the user, as `img_name.png`. Logos too.

## post.md

Only the sections of the platforms in `for:`, and always the descriptions:

```markdown
## Instagram caption

First line: goes on from the cover, under 100 characters, because the rest is hidden behind "more".

Two to five short paragraphs: what the slides leave out, such as how it felt or where it does not hold. Not the slides again. One question or request at the end, the same as on the last slide.

#three #to #five

## LinkedIn title

What to do with a pile of courses

## LinkedIn post

First line: the point or the moment as one plain sentence, under 140 characters; the rest is hidden behind "see more".

Three to eight short paragraphs of one or two sentences.

## Alt text

1. Cover: a stick figure shrugs under the words "I finished the course. I was clueless."
2. A chat about time boxing that ends with "How do I use it?"
```

| | Instagram caption | LinkedIn post |
|---|---|---|
| who reads | somebody with a minute, who liked the pictures | colleagues, who ask what it means for their work |
| what it adds | how it felt, where it does not hold | what happened, what it changed at work, what the author would do again; it must be understood without the document |
| at the end | save, send, one easy question | one question that people with experience can answer |
| hashtags | three to five | none to three, at the end |
| at most | 2,200 characters | 3,000 characters; the title about 58 |

**Write each for its readers;** the same text twice is noticed by the check. No "excited to share", no one-word lines, no claim the source does not carry.

**Alt text:** one line for each slide, in order: what is seen and what it says, for people who cannot see it. Numbers must stand in the source here too. When it is only for LinkedIn write it as well: it goes to anybody who asks for the words, and LinkedIn may offer no field for it.
