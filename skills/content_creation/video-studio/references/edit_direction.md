# The direction board

The user decides on this page, so it shows the film, not a description of it. `board` builds the storyboard, makes a finished picture of each beat, and puts together these key frames, the rough cut, what was removed, the rooms, the voice samples and the colours. You write the part between them, `edit/direction.md`, in this shape and under 300 words:

```markdown
# Direction

## What it is about
One or two sentences: subject, for whom, what stays with the viewer.

## The idea
The one picture that carries the film and how it develops.

## Style
- **Look:** ... **Colours:** what each one means
- **Presenter:** size, room, when cut out
- **Text and drawings:** what, how much, where
- **Transitions:** which, and what each is for
- **Sound:** effects and what causes them; music
- **Never:** ...

## Questions for you
- One line each, only what you cannot decide
```

## Finding the idea

Read the final text and write down for each passage what the viewer must understand. Then look for **one physical thing that can carry all of it**: a board that fills up, a desk, a map, a printed picture of the speaker. Everything new comes from that thing. Overlays that each come from somewhere else look like a template.

With a reference style, take its way of working (kinds of shots, pace, how text arrives, colours) and find your own thing for this subject. Drawings, wording and people are never copied.

## What footage makes possible

Use what only real footage can do; this is where a film looks expensive. The `camera` layer has four pictures on one clock, so they can replace each other in the middle of a word without a jump:

| content | shows | use |
|---|---|---|
| `main` | the graded picture | a good room |
| `room` | the person in the chosen room | the normal shot in this film |
| `person` | only the person | graphics behind their shoulders; a room that turns into a board (`wipe-left` from `room` to `person`, both at `0 0 100 100`) |
| `empty` | the room without them | the person vanishes and returns; a title written on their wall |

- **The film as an object:** `move-to` a smaller box over a paper sheet turns the shot into a print, a phone or a player while the person keeps talking.
- **The person moves aside:** `crop` a wider or narrower part to put them left or right and make room for a graphic.
- **Depth:** one note half behind the shoulder, one in front.
- **Inserts:** cut to a full-frame graphic or recording when a thing is named; the voice goes on. It also hides a joint.
- **Another room:** if even `soft` still shows what the room is, use `person` over a backdrop you draw (`img_backdrop.png`: dark, far out of focus, one or two lamps, fine grain). `rooms --rooms real,dim,soft,FILE` shows it beside the others.

`approve cut` prints where the face is and which parts of the frame are free. `build` reports layers that cover it.

## Measure

- The first three seconds: the face and one thing that moves.
- Something new every 3-6 s in an explainer, 2-3 s in a short, up to 10 s while the speaker tells something personal. After the strongest line, nothing.
- Words on a card get the same move, cue and length as the card; faded in on their own they stand beside it while it slides.
- One picture replacing another in the same place: the new one fades in on top, the old one goes out when that is done (`"word"+0.2s | cut-out`). Otherwise the screen is empty for a moment.
- When a full picture leaves, the next one must already have something on screen. Check the seconds between the `cut-out` and the first entrance: a lone label or an empty ground for a second looks like a mistake, and a still from the end of the beat does not show it.
- Between a third and a half of the time the presenter, the rest graphics and recordings, unless the reference does it differently.
- One new thing at a time, on the word that names it. Text of one to four words; the voice says the rest.
- One effect used once beats five effects. At most two special moments (vanish, shrinking film) a minute.
- Hard cuts are normal. A transition has a job, for example a wipe for every change between room and board.
- Every sound has a visible cause, and the voice leads: short, dull and quiet (`vol=0.15`) for whatever repeats.

## Footage the user must supply

First try to draw it, take it from the recordings, or do without. Real places, hands, products, faces and other programs have to be filmed. `edit/footage_needed.md`:

```markdown
| file | what to film | how | length | used for | without it |
|---|---|---|---|---|---|
| pickups/hands_keyboard.mov | hands typing, from above | landscape, window light, phone lying still | 6 s | 0:12, "I write code" | drawn keyboard |
```

Always name what happens without it, so the film never waits for it.
