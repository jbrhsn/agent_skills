# Look: type, colour, texture

Contents: [Start from the subject](#start-from-the-subject) · [Type](#type) · [Colour](#colour) · [Surface](#surface) · [Machine-made habits](#machine-made-habits) · [Yes or no](#yes-or-no)

## Start from the subject

Ask where this subject lives and what printed things surround it. Then borrow the logic, not just the colours.

| Subject | Its own world | What that gives |
|---|---|---|
| Space launches, India | matchbox labels | two inks and cream, a sunburst, a frame, tall capitals |
| Filter coffee, Kerala | steel, brass, banana leaf | deep green ground, metal gradients, Malayalam lettering as the picture |
| Household water | roof tank, bathroom tiles | flat blocks of glaze colour, a thick dark rim |
| Exam metaphor | exam paper, red pen | ruled lines, handwriting, one red |

These are examples of the thinking. Your subject is different, so your answer should be too. If two different briefs lead you to the same palette and font, one of them is wrong.

Name three things the piece should feel like ("municipal, sturdy, a bit funny") and one it must not ("corporate"). Check every later choice against them.

## Type

`ig.py fonts` lists eleven bundled families. Any font on the computer also works, but then only the PNG and PDF look the same everywhere.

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

Defaults that usually work:

- One family with a big change of weight and width beats two similar families. Add a second only for a clear second voice, such as handwriting for comments.
- Big titles: line-height .84 to .95, letter-spacing 0 to -.03em, `font-kerning: normal`. Look at where a descender (g, p, y, j) meets a tall letter below. If they touch, move a word with `<br>`.
- Body: line-height 1.25 to 1.45. Weight 500 on coloured ground.
- Columns of numbers: `font-variant-numeric: tabular-nums`.
- `text-wrap: balance` for short centred text. For a hyphenated word that must stay together, use `white-space: nowrap`.

## Colour

- Choose the ground first. It is most of the picture. A saturated or dark ground is as normal as a pale one, and is usually more memorable.
- Dark navy or slate with cream text and an orange accent is where most drafts land. Use it when the subject is dark itself. Otherwise try the colour the subject is known for, at full strength and across the whole page.
- Then one ink for text, one accent for the point, and one or two supporting colours. Give the accent one meaning only.
- For data, make everything quiet except the item in the title.
- Mix greys and shadows from the ground colour, not from black: `color-mix(in oklch, var(--ground) 80%, var(--ink))`.
- For steps of one colour use `oklch(L C H)`, change L evenly and lower C at the ends. Colours with equal L look equally strong.
- Contrast: 4.5:1 for text, 3:1 for very large text and for shapes that carry meaning. `make` measures it, also on gradients.
- Never let colour alone carry meaning. Add a label, a position or a shape. Red against green fails for about 1 man in 12.
- A title in the same colour as the object behind it disappears where they meet.

Ways to find a palette: take four colours from a real thing in the subject; or limit yourself to two inks plus paper and let overlaps make a third (`mix-blend-mode: multiply`); or keep one strong hue in three depths plus one opposite.

## Surface

Flat is a fine choice. If the subject has a material, a little goes a long way:

- **Paper:** `box-shadow: 0 2px 0 #0002, 0 14px 30px #0002`, turned by 1 to 3 degrees.
- **Print grain, halftone, wobbly ink:** SVG recipes in the drawing reference.
- **Metal, glass:** a gradient across the form, with one bright band off-centre.
- **Depth:** two or three layers that get paler and bluer with distance.

Use one kind of surface for one piece. Grain, glow and glass together look like a filter pack.

## Machine-made habits

These appear when nobody decided. Any of them can be right for a reason; none is right by default. Aim to avoid at least ten of the twelve.

- Cream ground, high-contrast serif title, terracotta accent
- Near-black, navy or slate ground with cream text and one bright accent, or a purple to blue gradient
- Equal rounded cards with a soft shadow and a coloured left edge
- An icon in a tinted circle above every heading
- A tiny letter-spaced capital label over every section
- Numbered badges 01, 02, 03 on things with no order
- Thin hairlines and boxes around everything
- Emoji as icons
- Decorative blobs, dots or grids with no meaning
- Everything centred
- A pill or badge that says nothing
- Inter or the system font at normal weight, everywhere

## Yes or no

1. Could someone guess the subject from the colours and type alone?
2. Is there one colour that you would miss if it were gone, and none that you would not?
3. Is the type doing something: size, width, weight, place?
4. Does it avoid at least ten of the twelve habits above, and is each remaining one deliberate?
5. Would it look out of place in a slide-template shop?
