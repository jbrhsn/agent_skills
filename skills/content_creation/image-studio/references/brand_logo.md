# Logo

Contents: [What to make](#what-to-make) · [Ideas for a mark](#ideas-for-a-mark) · [Drawing it](#drawing-it) · [The word](#the-word) · [An existing logo](#an-existing-logo) · [The proof sheet](#the-proof-sheet) · [What you get](#what-you-get)

## What to make

For a personal channel the name in good letters does most of the work, and a small mark fills the round profile picture. Make both. If the mark does not get good in three tries, use the wordmark and one letter (`--initials NB`): plain and clean beats clever and muddy.

## Ideas for a mark

One idea, never two. The strongest simple marks do one of these:

- **A letter with one thing done to it:** a bite, a slot, a bar replaced by an object from the topic. The bars of a chart cut out of a D.
- **Negative space:** the object is what is missing.
- **One object at its most typical angle,** three or four shapes.
- **The signature detail** itself, thickened.

Write the idea in one line first. If it needs "and", cut it.

Avoid: speech bubbles, light bulbs, brains, gears, globes, swooshes, a letter in a plain circle.

## Drawing it

Draw on a square of 100 units, with whole numbers:

```html
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
  <path fill="#e4572e" d="M8 6h40a44 44 0 0 1 0 88H8z"/>
  <path fill="#f4efe4" d="M22 58h13v22H22zM42 42h13v38H42zM62 26h13v54H62z"/>
</svg>
```

- **Only plain fills and strokes.** No text, gradient, filter or mask; the tool must be able to turn it into one colour.
- **Nothing thinner than 7 units, no gap smaller than 6.** At 32 px that is 2 px.
- **Two colours at most:** the signature, and the ground showing through.
- **Fill the square.** Leave no margin; the tool adds it.
- Round shapes go a little past the line of flat ones, or they look small.
- At most 6 separate pieces.

Letters inside a mark: get them as shapes from `bk.py logo --text "D"` and copy the path from `logo/source/word.svg`.

## The word

`bk.py logo --text "DATA DIARY"` sets the name in the headline font. `|` starts a new line, `--spacing -0.03` tightens, `--colour brand` paints it in the signature colour, `--font` and `--weight` override. Then make one letter yours: `logo/source/word.svg` has one path per letter. Cut a corner, join two letters, replace the dot. One change is enough. Bring it back with `--word brand/logo/source/word.svg`.

**Malayalam and other joined scripts:** a browser shapes the word once, then its outline is taken. Without a local browser the tool writes a page and tells you which screenshot to save. Ask a reader to check it. A name in two scripts: set both at the same optical size, the one with the larger letters a little smaller, and check that both fonts carry the same weight.

## An existing logo

**Read the user's own logo rules first** (a PDF, a page, a note): forbidden colours, free space, a version for dark ground. They win over everything here. Give files they already have: `--dark FILE` for dark grounds, `--avatar FILE` for the round profile picture. The tool makes only what is missing.

`--full FILE` takes SVG or a flat picture. It is cleaned, never redrawn. A picture is traced; ask for the original SVG when the edges matter. The small symbol is taken from the left or top part of the logo when a clear gap divides it from the words; otherwise give it with `--mark` (part of the SVG, or a cropped picture). Where a colour is too faint on one ground, that version gets the nearest readable tone and the report says so. If their brand rules forbid that, use the one-colour version there.

## The proof sheet

Look at `logo/proof.png` and answer:

1. Squint at the 32 px tile. Is it still that thing, or a blob?
2. In the round picture, does anything touch the edge?
3. In one colour, is the idea still there?
4. Do mark and word look equally heavy? If not, thicken the lighter one.
5. Is the space between mark and word about half the mark's height or less, so they read as one?

"WRONG" from the size test means detail disappears: thicken, remove a piece, enlarge a gap.

## What you get

`full`, `stacked`, `mark`, `word`, each as `-on-light.svg`, `-on-dark.svg`, `-one-colour.svg` (follows CSS `color` when placed inside the page), and `.png` in both grounds, white and black. `avatar.png` (800 px) and `favicon.png` (64 px). Letters are shapes, so no font is needed.
