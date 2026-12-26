# Look: colour, type, surface

Contents: [Borrow from the subject](#borrow-from-the-subject) · [Colour](#colour) · [Type](#type) · [Things](#things) · [Machine-made habits](#machine-made-habits) · [Yes or no](#yes-or-no)

## Borrow from the subject

Ask where the subject lives and which printed or built things surround it: signs, tickets, packaging, maps, tools, tiles, uniforms. Borrow their logic: how many colours, how letters look, how edges are made.

| Subject | Its own world | What that gave |
|---|---|---|
| Life of an order | metro map | thick round lines, stops, tall capitals, white ground |
| Pressure cooker | enamel and brass | red ground, steel object, brass names |
| UPI payment | shop sign at a market | full yellow, black shapes, green for money |

These show the thinking. Your subject is different, so your answer is too. If two topics lead you to the same colours and font, one of them is wrong.

## Colour

- **Ground first.** It is most of the picture. Strong colour is as normal as pale.
- Then one ink, one colour for the main path, one or two for supporting things. The strongest colour goes to the answer and nowhere else.
- Colour means one thing in the whole diagram. If red is "goes wrong", nothing else is red.
- Never colour alone: add a dash, a thickness, a shape or a word. About 1 man in 12 confuses red and green.
- Text contrast 4.5:1, large text and lines 3:1. The check measures it.
- Greys and shades come from the ground: `color-mix(in oklch, var(--ground) 80%, var(--ink))`.

## Type

`dg.py fonts` lists eleven families. One family with a big change of weight and width is usually enough.

| Family | Good at |
|---|---|
| Archivo | wide or narrow signs, `font-stretch:62%` to `125%`; dull at normal width |
| Bricolage Grotesque | friendly, slightly odd headlines |
| Hanken Grotesk | quiet labels at any size |
| Newsreader | nature, history; italics for the words on lines |
| Bitter | workshop, kitchen, field guide |
| Big Shoulders | transport, sport, tall capitals; not below 28 px |
| Martian Mono | code and instruments; very wide |
| Caveat | notes by hand only, 36 px or more |
| Fredoka | children, play, food |
| Gloock | one dramatic headline |
| Anek Malayalam | Malayalam with matching Latin; line-height 1.1 or more |

Malayalam also works inside any other bundled family: the letters are borrowed from Anek Malayalam.

Sizes at 1920 px wide: title 70 to 120, names 40 to 60, words on lines 36 to 42, source line 26 or more. At 1080 px wide: title 70 to 110, names 34 to 48, words on lines 28 to 34.

## Things

- Same kind of thing, same treatment. Different kind, clearly different shape, not only another colour.
- One way of drawing for all: all outlined with one thickness, or none.
- Names sit in the same place for all things: below, or inside.
- A soft shadow under every box says nothing. A thick base, a side plane or a rim says "object".

## Machine-made habits

These appear when nobody decided. Each can be right for a reason, none by default.

- Row of equal rounded boxes, thin grey arrows
- Navy or near-black ground, cream text, one orange or cyan accent
- Cream ground, serif title, terracotta accent
- Every box another pastel colour with no meaning
- An icon in a tinted circle above each name
- A small capital label above every group, badges 01, 02, 03 for things without order
- Dashed frames around groups that the eye already sees
- Glow, glass and gradient on boxes
- Everything centred, everything the same size
- Inter or the system font at normal weight

## Yes or no

1. Would someone guess the subject from colour, type and shapes alone?
2. Is the most visible thing the answer to the question?
3. Can you say what each colour means?
4. Does it avoid at least eight of the ten habits?
