# Look: type, colour, texture

Contents: [Start from the subject](#start-from-the-subject) · [Type](#type) · [Colour](#colour) · [Surface](#surface) · [Across scenes](#across-scenes) · [Machine-made habits](#machine-made-habits) · [Yes or no](#yes-or-no)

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

`st.py fonts` lists eleven bundled families; `make` puts the ones you name into the file. Other fonts look different on another computer. For other scripts, such as Devanagari or Tamil, name a font that the recording computer has, and say so.

| Family | Good at | Watch out |
|---|---|---|
| Archivo | wide or narrow posters, dense data. `font-stretch: 62%–125%` | At 100% and normal weight it is anonymous. Push the width or weight. |
| Bricolage Grotesque | warm, odd headlines | Heavy and narrow: keep letter-spacing near 0, or letters collide |
| Hanken Grotesk | quiet text at any size | Too calm for a loud title, unless it is very large and heavy |
| Newsreader | stories, nature, history; lovely italics | Thin strokes vanish on dark ground below about 28 px. Use weight 500. |
| Bitter | almanac, workshop, field guide | Heavy as long text |
| Big Shoulders | signs, transport, sport, tall narrow gaps | Needs size. Weak below 28 px. |
| Martian Mono | instruments, code, coordinates | Very wide. Short strings only. |
| Caveat | notes on a drawing, handwriting | Never for a title or data. 48 px or more. |
| Fredoka | children, play, food | Childish on serious subjects |
| Gloock | one dramatic serif headline | One weight. Too contrasty when small. |
| Anek Malayalam | Malayalam with matching Latin | Ascenders are tall: line-height 1.05 or more |

Defaults that usually work:

- One family with a big change of weight and width beats two similar families. Add a second only for a clear second voice, such as handwriting for comments.
- Sizes on a 1920 px wide stage: titles 80 to 180 px, one giant number up to 400 px, labels 36 px or more, nothing below 29 px.
- Big titles: line-height .84 to .95, letter-spacing 0 to -.03em, `font-kerning: normal`. Look at where a descender (g, p, y, j) meets a tall letter below. If they touch, move a word with `<br>`.
- Body: line-height 1.25 to 1.45. Weight 500 on coloured ground.
- Columns of numbers: `font-variant-numeric: tabular-nums`.
- `text-wrap: balance` for short centred text. For a hyphenated word that must stay together, use `white-space: nowrap`.

## Colour

- Choose the ground first. It is most of the picture. A saturated or dark ground is as normal as a pale one, and is usually more memorable.
- Dark navy or slate with cream text and an orange accent is where most drafts land. Use it when the subject is dark itself. Otherwise try the colour the subject is known for, at full strength and across the whole page.
- Several scenes, one world: pick three or four strong grounds from the subject and give each scene one of them. The change of colour tells the viewer that a new thought starts.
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

## Across scenes

A deck looks cheap when every scene is a title at the top left with something below it. Move the main thing: full bleed, left half, a close-up that leaves the screen, one word in the middle, a split screen, a strip along the bottom. Let one object return, bigger or changed, so the viewer recognises it (`data-morph` lets it travel).

Motion has a style too. A heavy machine moves late and hard; a cell drifts; paper slides. Choose one way for things to enter and use it everywhere, with one exception for the big moment. Everything fading up in turn is the slide-template look.

## Machine-made habits

These appear when nobody decided. Any of them can be right for a reason; none is right by default. Aim to avoid at least twelve of the fourteen.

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
- Small text in a card in the middle of a big empty stage
- A visible page number, progress bar or logo in every scene

## Yes or no

1. Could someone guess the subject from the colours and type alone?
2. Is there one colour that you would miss if it were gone, and none that you would not?
3. Is the type doing something: size, width, weight, place?
4. Does it avoid at least twelve of the fourteen habits above, and is each remaining one deliberate?
5. Would it look out of place in a slide-template shop?
