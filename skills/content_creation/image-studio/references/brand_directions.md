# Three directions

Contents: [Find the world](#find-the-world) · [Make them different](#make-them-different) · [The signature detail](#the-signature-detail) · [The sample post](#the-sample-post) · [A worked example](#a-worked-example) · [What to avoid](#what-to-avoid)

A direction is not a colour scheme. It is a place the brand comes from. "Warm, modern, trustworthy" fits every bank and bakery. "The paper ticket a conductor tears off" fits one channel, and it hands you the colour, the letters and the detail for free.

## Find the world

Write ten concrete things from this person's subject, life or audience. Not feelings: objects, places, printed matter, tools, signs. For a channel that explains data to busy people: receipt roll, bus timetable, weather map, school graph paper, market scale, ledger, train board, thermometer, tailor's tape, price chalkboard.

Cross out the three everyone in this field uses (for data and AI: glowing network, robot, blue circuit). From the rest keep three that:

- have a **colour** you can point at,
- have a **way of making letters** (stamped, painted, typed, engraved, chalked),
- have a **small part** that can be drawn in one shape and repeated.

## Make them different

If two directions could be mixed up from across the room, one of them is wasted. Change at least three of these between any two:

| | One end | Other end |
|---|---|---|
| Ground | paper, light | night, dark, or the signature colour itself |
| Letters | tall condensed capitals | wide round / quiet serif / typed |
| Feeling | loud, quick | slow, close |
| Shape | hard cut, square | soft, round, hand-made |
| Picture | flat shapes | line drawing, texture, big type only |
| Risk | the user would expect it | the user would not |

Make one safe, one bold, one odd. The odd one is often chosen.

`bk.py compare` reports directions that share a colour, a font or the page structure.

## The signature detail

One small thing drawn in one colour, that can be used big or tiny and still be known:

- **A mark of making:** punched holes, a stamp edge, a torn strip, a staple, registration crosses.
- **A gesture:** an underline with one kink (one, not a zigzag; thick enough to see from across the room), a circled word, a tick, a bracket.
- **A cut:** one corner missing, a notch, a tab, a slanted end.
- **A measure:** ruler ticks, a dotted route with one stop, a dial.

Test: draw it from memory after one look. If you need two looks, simplify. Save as `signature.svg` with `currentColor`, a `viewBox`, and an empty ground. In a page:

```html
<span class="brand-signature" style="width:320px;height:60px;color:var(--brand)"></span>
```

It must stand out from **everything** behind it: signature colour on a signature-coloured bar is invisible. Where it crosses two grounds, use a colour that shows on both.

It has a job: closes a headline, marks a number, holds the source line. It never sits in a corner as decoration, and it need not sit in the same place each time.

## The sample post

One real sentence the user would publish, never "Your headline here". Same words in all three, so only the look is compared. Write `sample.html` in each folder; `bk.py compare` then makes the `brand.css` it links (run it again after a change in `DESIGN.md`):

```html
<!doctype html><html lang="en" data-size="1200x1200"><head><meta charset="utf-8">
<link rel="stylesheet" href="brand.css">
<style>
body{margin:0;width:1200px;height:1200px;overflow:hidden;position:relative;background:var(--ground);color:var(--ink);font-family:var(--font-body)}
h1{font:var(--display-weight) 190px/.9 var(--font-display);margin:0}
</style></head><body> … </body></html>
```

- One huge thing fills half the square or more. In at most one of the three it is letters or a number; in the others it is **drawn** (inline SVG) from that world: the ticket itself, the window, the sign.
- The signature colour covers something big, once.
- The signature detail is visible and has a job.
- Three texts at most, none under 30 px.
- **Text gets its own free area.** Plan it before you draw, and put it somewhere else in each direction: words at the bottom in one, down a side column in the next, inside one big flat shape in the third. Text goes on a drawing only when it lies fully inside one flat part of it. Later elements cover earlier ones, so write the drawing first and the text after it.
- The headline is big: 120 px or more, or half the width. Fill the square; a small drawing with empty ground around it looks unfinished.
- Colours by name (`var(--brand)`, `--ground`, `--ink`, `--on-brand`, `--second`, `--third`), so a later change follows.
- Arrange each one in its own way: one with the big thing in the middle, one running off an edge, one split or framed. "Colour block above, headline below" twice is one direction in two paints. Say the three arrangements in one line each before you write any page.
- The drawing is about the sentence, seen from that world. A post about a tap shows a tap in chalk, in stitches or in tape, not chalk, stitches or tape alone.

`compare` measures hidden, faint and cut-off text in a browser and writes `compare.png`. Look at that picture: measured is not the same as good. Letters that run off the edge or overlap on purpose: put `data-ok="clip"` or `data-ok="overlap"` on that element (also `contrast`, `cover`). With no browser there is no `compare.png`: it writes a `sample.check.html` for any browser tool and says that nothing was measured; then tell the user so.

Write the Overview in each `DESIGN.md` too: its first two sentences appear under the picture and tell the user what the world is.

## A worked example

`assets/brand/examples/` holds a made-up channel, "Night Bus", stories from the last bus home. Same sentence, three worlds:

| | Ticket | Window | Stop sign |
|---|---|---|---|
| World | the paper ticket the conductor tears | rain on the glass at night | the enamel sign at the stop |
| Ground | thin pink paper | deep blue-green night | the yellow itself |
| Letters | tall printed capitals | a narrow quiet serif | wide heavy sans |
| Detail | row of punched holes | one bent raindrop track | route line with one stop |
| Feels | quick, everyday | slow, close | loud, public |

Open `compare.png`, then one `sample.html`. Take the method and the ambition, never these colours, fonts or layouts.

## What to avoid

- Dark navy with one bright accent, purple gradients, glass cards, glowing nodes. They say "made by a machine".
- A direction named after a mood. If you cannot photograph it, it is not a world yet.
- Three accents of equal strength. One colour is the signature; the others serve it.
- A signature colour picked because it is "professional". Look at the user's five nearest neighbours and take what none of them has.
