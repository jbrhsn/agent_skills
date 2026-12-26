# Design: idea, look, order

Contents: [The idea](#the-idea) · [Look](#look) · [Type](#type) · [Colour](#colour) · [Order](#order) · [Habits to refuse](#habits-to-refuse) · [Yes or no](#yes-or-no)

## The idea

A sheet people keep has a shape they remember. Find it in the topic, not in a style:

1. List what the topic is made of: objects, places, tools, gestures, printed things around it.
2. Write three one-line ideas in which one of these **carries the answers**. "The tyre itself, with its code large on the rubber, and the same code taken apart below."
3. The first one is what everybody would make. Take it only if it wins.

Test: cover the words. Can you still guess the topic? Does the shape make an answer easier to find? Both yes: build it.

Some topics have no object, such as commands or grammar. Then the idea is in the **material**: the command and its effect drawn as blocks, the sentence with its joints visible, the terminal line at poster size. Large, well-set type with one strong device is a full idea.

The drawing gets 20 to 45% of the first page. More than that starves the answers; less looks like a sticker.

## Look

Ask where this topic lives and what is printed there: seed packets, road signs, sewing patterns, lab labels, bus maps, sports floors, tins, receipts, school slates. Borrow its logic: number of inks, thickness of lines, shape of labels, tone of the capitals.

Write the choice in one line before any CSS, for example "road sign: one flat blue, white rounded lines, wide heavy letters". Another topic must give another answer. If the last sheet you made has the same ground colour, type or arrangement, change it.

## Type

`cs.py fonts` lists the bundled families.

| Family | Good at | Watch out |
|---|---|---|
| Archivo | wide or narrow posters, dense data. `font-stretch: 62%–125%` | At 100% and normal weight it is anonymous. Push the width or weight. |
| Bricolage Grotesque | warm, odd headlines | Heavy and narrow: keep letter-spacing near 0, or letters collide |
| Hanken Grotesk | quiet text at any size | Too calm for a loud title, unless it is very large and heavy |
| Newsreader | stories, nature, history; lovely italics | Thin strokes vanish on dark ground below about 28 px. Use weight 500. |
| Bitter | almanac, workshop, field guide | Heavy as long text |
| Big Shoulders | signs, transport, sport, tall narrow gaps | Needs size. Weak below 28 px. |
| Martian Mono | instruments, code, coordinates | Very wide. Short strings only. |
| Caveat | notes on a drawing, handwriting | Never for a title or data. 36 px or more. |
| Fredoka | children, play, food | Childish on serious subjects |
| Gloock | one dramatic serif headline | One weight. Too contrasty when small. |
| Anek Malayalam | Malayalam with matching Latin | Ascenders are tall: line-height 1.05 or more |

- One family with a big change of weight or width is enough. A second one only for a second voice, or code.
- Three sizes: title, headings, text. Make the steps large: 100, 44, 28 on a share page.
- Title: line-height .84 to .95, letter-spacing 0 to -.03em. Malayalam: 1.1 or more, letter-spacing 0.
- Text: line-height 1.15 to 1.35, weight 500 or more on a coloured ground.
- `text-wrap: balance` on headings. `white-space: nowrap` on short commands and on numbers with their unit.
- Columns of numbers: `font-variant-numeric: tabular-nums`.
- Malayalam: `font-family:"Anek Malayalam"`; set `<html lang="ml">`. Words are long, so give columns room.

## Colour

- **Ground first.** It is most of the page. A full strong colour is as normal as a pale one. White is a choice for paper, not a default.
- Then one ink, one accent with **one meaning**, and at most two more colours that each stand for something, such as blue for the left table and red for the right one. Use them the same way on all pages.
- For print, prefer a pale or white ground with strong ink. A dark full page eats toner; tell the user.
- Text contrast 4.5:1 or more. `make` measures it.
- Never colour alone: add a word, shape or place. Red against green fails for about 1 man in 12.
- Greys and tints come from the ground: `color-mix(in oklch, var(--ground) 80%, var(--ink))`.

## Order

- One thing wins from across the room, then the headings, then the text. Squint: three levels must remain.
- Align edges. Two starts that are 4 px apart look like a mistake.
- Space inside a group is smaller than space between groups, about 1 to 3.
- The reader's path is one direction: down, or left to right, or along the drawing. Not a mosaic.
- Margins of 44 px or more on a share page. Drawings may run off the page, words may not.
- Leave some rest. A page filled to the last corner is slower to search.

## Habits to refuse

They appear when nobody decided. One can be right for a reason; none is right by default.

- A grid of equal rounded cards, with a shadow or a coloured left edge
- Navy, slate or near-black ground with cream text and one orange or cyan accent; or cream paper with a serif title and terracotta
- An icon in a tinted circle above every heading
- Tiny letter-spaced capitals over every section
- Badges 01, 02, 03 on things that have no order
- A different bright colour for each section, with no meaning
- Thin lines and boxes around everything
- Emoji as icons; blobs, dots and grids as filler
- A band at the bottom with a slogan, "Pro tip" or "Save this"
- "Ultimate", "Master", "Made easy" in the title

## Yes or no

1. Cover the words: is the topic still there?
2. Is the most needed answer also the most visible one?
3. Does each colour mean one thing?
4. Is every drawn part true, and does it answer something?
5. Are all habits above gone, or there for a reason you can name?
