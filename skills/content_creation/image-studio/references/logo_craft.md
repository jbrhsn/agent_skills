# Craft: drawing it, and judging it

## Form

- **One idea, one surprise.** Everything else in the mark is quiet, so that the one thing is seen.
- **Few sizes.** Choose a unit, such as the width of the main line, and build the rest from it: 1, 2, 3 units. Two or three line widths at most, clearly different; one that is nearly the same looks like a mistake. The same for angles (one or two), and for corner radii.
- **A grid is a helper, not a proof.** Circles and golden sections make nothing beautiful. When the eye disagrees with the grid, the eye wins.
- **Optical corrections.** Round and pointed forms must be 2 to 4 % larger than square ones to look as large. A horizontal line looks thicker than a vertical one: make it 3 to 6 % thinner. A triangle sits in the middle by its weight, not by its box. The part below looks smaller, so the middle bar goes a little above the middle.
- **Gaps are shapes too.** A gap that separates two areas is at least as wide as 1/30 of the mark, and the same everywhere. Look at the white; it must be as well formed as the black.
- **Joins.** Curves run into straight lines without a kink. Lines that meet at a sharp angle fill up when small: cut a little out.
- **Balance.** Is it symmetric, use `mirror()`. Is it not, make it clearly so, and give the smaller side more weight, contrast or distance.
- **Direction.** To the right and upwards reads as progress; closed and symmetric as calm; tilted as speed. Choose it, do not get it by accident.
- Figures and animals: fewer than ten shapes. The outline alone must tell the animal. Eyes stay white on a dark ground: `on_dark()`.

## Letters

- Choose the typeface by its structure, not its label: does its curve, its stroke end or its weight repeat something in the mark? Lines of the mark and stems of the word have about the same thickness, or a clearly different one.
- Set the spacing by eye after the script did it: capitals need more (`tracking` 40 to 200), small letters little (-20 to 20), heavy faces less. Watch the pairs AV, LT, To, ry, LA; correct them with `kern`.
- Change one letter, not all. A cut, a joined pair, a different dot, a longer leg. The others must stay calm, and the changed one must still be read.
- High contrast faces (Bodoni, Playfair, Fraunces) get hairlines that vanish; a smaller `opsz`, such as 18, makes them sturdier.
- Very common choices, such as Poppins, Montserrat-like or Pacifico, need a reason. Do not stretch letters; choose a face with a width.
- A tagline is under 5 words, plain, and is left out below 200 px.

## Colour

- First black. Then one colour that carries the brand, and perhaps one small area of a second. The accent covers less than a third, and stands where the idea is.
- Choose against the field: write down the colours of three competitors and go elsewhere on the wheel. Do not explain colours with folklore ("blue is trust"); explain them with distance and with the place where they are seen.
- Deep, slightly muted tones look more expensive than pure ones. An off-black (`#1B1F2A`) and an off-white (`#F6F1E7`) are calmer than black and white.
- On dark, colours need to be lighter: set `accent_dark`. Contrast of the main colour to its ground is at least 3, better 4.5.
- Red and green of the same lightness are one colour for one man in twelve; differ in lightness too.

## Mark and word together

- The gap between them is about the width of a letter to the height of the word. Too near is one clump, too far are two logos.
- Beside the word: the mark is 1.4 to 2 heights of the word. Above it: 2.5 to 4.
- One of them leads. A detailed mark gets a quiet word; a special wordmark gets no mark at all.

## Judge the board

Look at the whole board first, for three seconds, and look away. Which two do you remember? Then give each concept 0 to 2 points and redraw or throw out everything below 9:

1. **Idea**: can you say it in one sentence, and does it come from this brief? Would it fit any other company just as well (0)?
2. **Memory**: is there one thing you could sketch from memory?
3. **Difference**: in its field, and from the seven others on the board?
4. **Simplicity**: is there nothing left that can be taken away?
5. **Craft**: widths, gaps, curves, spacing between letters, balance?
6. **Small**: at 16 px, does it still have its own outline?
7. **Fitting**: the right feeling for these people, and not dated in ten years?

Then ask: what else could a stranger see in it? Turn it upside down and mirror it in your mind; look for body parts, religious and political signs, letters that form a word, and other brands. If something is there, change the form or drop it, and mention doubts to the user.

## Judge the proof

- In colour: does the eye go to the idea first?
- On dark: no eyes, faces or shadows turned round; nothing glaring.
- Black and white: is the idea still there?
- 16 px enlarged: a clear outline, or grey fog? If fog: `icon()` with fewer parts, not a smaller copy.
- Profile picture: does it fill the circle well (`avatar(scale=...)`), and is the ground better in colour?
- Free space: does it look centred, or only measure so?
- Channel, tab, card: would you believe that this is an existing company?
