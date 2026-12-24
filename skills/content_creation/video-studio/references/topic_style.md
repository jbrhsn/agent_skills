# The two text files

On this page: the layout of `video_style.md` (settings, structure, layout, drawing, text, motion, sound, editing), then that of `ideas.md`.

Keep the headings as they are: the check and the next flows look for them. If something cannot be known, write "not known" and why. Leave out nothing silently.

If the outlier check was not `OUTLIER` or `STRONG OUTLIER`, put this under the title of both files, completed: `Disclaimer: this video is not confirmed as an outlier (reason), so nothing here shows that its idea or style brings views.`

## video_style.md

Aim for 80-140 lines. Each statement should let two people make the same thing. "Dramatic lighting" fails; "one warm cone of light from a small lamp at the top, everything outside it black" passes.

````markdown
# Style: short name for the style

From: title, channel, link, length, views, date. Outlier check: the script's verdict and multiple.

Picture: look at [video_style.png](video_style.png) before drawing anything. It is a reference for the style, not material to use.   (leave this line out if there was no video file)

## In one line

What it looks like and what happens in it, in a sentence a stranger could draw.

## Why it works

3-6 points, the strongest first, each with its evidence (a time, a comment and its likes, a replay peak, a comparison with the channel's other videos). Mark guesses with "probably".

## Settings

```yaml
format: 1080x1920
fps: 30
length: 20-30 s
look: line                    # nearest look of the storyboard flow: line (default when none fits), whiteboard, paper or editorial; say below what differs
max-still: 0.5                # longest time in seconds without a change
captions: off
voiceover: none               # only if the film has no voice; otherwise leave this line out
music: slow build, drop at 80% # what to look for, never the original track
color-ground: "#050505"       # names by meaning, hex from the report
color-ink: "#D6D6D6"
color-accent: "#958979"
font-display: JetBrains Mono  # nearest free font, checked against a zoom
font-body: JetBrains Mono
```

What each colour is for, and how much of the picture it takes.

## Structure

| time | share | what happens | why it is there |
|---|---|---|---|

From the first frame to the last, then how to stretch or shorten it. State the hook (what is there at 0.0 s), the question, when it is answered, the last picture, and whether it loops.

## Layout

Where things are, as `x y width height` in % of the frame, read off a zoom ruler (to the nearest 1-2%, so no need to mark them as estimates): each zone, the subject, the text, the empty parts. What stays in place all the time and what changes.

## Drawing

How figures, objects, ground and light are made: line or solid, shading, texture, proportions, faces or none, level of detail. For real footage: shots, lens, light, setting, people. Then **one prompt or build note** that would recreate the look with an own, new character or object.

## Text on screen

Every kind of text: job, words per line, capitals, font, weight, size in % of frame height, letter spacing, colour, place, when it comes and goes. Copy one or two examples.

## Motion

What moves and what never does; how (constant, eased, stepped, jerky); how long one cycle or change takes; the camera; transitions with their length; cuts per minute.

## Sound

Voice (words per minute, tone) or none; music (kind, pace, how it builds, where it drops); effects and what triggers them; loudness; silences. Say what was measured and what nobody has listened to.

## Editing

Only for a reference studied with `--style-only`, or when the original is real footage. Written for someone who will cut **other** footage this way:

- **Kinds of shots:** presenter, insert, graphic, screen, archive ... with the share of the time and the usual length of each (join letters that are the same place).
- **Rhythm:** cuts per minute per part, how long the presenter speaks before something interrupts, what comes back.
- **Presenter:** size and place in the frame, background, light, whether the size changes between cuts.
- **Inserts and overlays:** what triggers one, where it lies, how it arrives and leaves, and how long it stays.
- **Transitions:** cuts or others, with their length; look at one strip before you name one.
- **Grade:** warm or cold, contrast, how dark the background is against the face, with hex colours.
- **Carries over:** what can be done to a plain recording of someone talking or of a screen.
- **Does not carry over:** what needs to be filmed, and the nearest thing that can be drawn instead.

## Never

What would break the style: 4-8 short lines, from what is noticeably absent in the film.

## Make another

- **Keep:** the 3-5 things without which it is another style.
- **Change:** what must be your own: characters, objects, story, wording, music.
- **To edit existing footage in this style:** the few steps that carry it over, or why it cannot be done.
- **Steps:** which of the settings, assets and moves to prepare first, and anything the other flows cannot do.
- **Test:** 4-6 things to check on a still or with a clock, such as "with the sound off, a stranger can say who is ahead at 10 s".
````

## ideas.md

````markdown
# Ideas from: title of the original

## The idea underneath

Two or three sentences: the pattern without its subject, so that it can be filled again. Then why it probably travelled, and what is already worn out by copies (from the search).

## 1. Working title

- **Kind:** near, middle or far, as in step 6
- **First frame:** what is on screen at 0.0 s, words included
- **Story:** what happens, in 2-3 sentences with the change the viewer can see
- **Ending:** the last picture or line, and what people will argue about or send on
- **Why it can travel:** which part of the original's pull it keeps, and what is new
- **Already there:** what the search found, with views, and how this one differs
- **Effort:** low, medium or high, and the hardest thing to make

(... to ## 10.)

## What to make first

Which one or two, why, and the cheapest way to test it. One line saying that the order is a judgement from evidence, not a forecast.
````

Titles are ones the user could publish, under about 60 characters. No idea may be the original with a word changed.
