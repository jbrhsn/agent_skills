# Starting from a logo, a sketch or a picture

## Look before you change

`$LOGO audit FILE --dir DIR` measures it and shows it in one colour, blurred, on dark, and at 64, 32 and 16 px. Tell the user, in this order and in plain words:

1. **What works and stays.** What would a regular customer describe from memory? A colour, an outline, a letter. That is what the logo is worth; count it before you touch anything.
2. **What does not work,** with the measured reason: vanishes at 32 px, five colours, no contrast on dark, thin lines, three typefaces, a cliché of the field.
3. **How far to go.** Recommend one, and let the user decide:

| | When | What changes |
|---|---|---|
| Clean up | it is known and liked | geometry, spacing, colours exact; nobody notices, everything works |
| Evolve | the idea is right, the drawing is not | the same idea in fewer and better forms |
| Start again | no idea in it, or the business has changed | only the name stays, perhaps a colour |

For "make it classier" draw all three: concepts 01 and 02 clean up, 03 to 05 evolve, 06 to 08 start again. Say on the board which is which.

## Making it new

```bash
$LOGO trace source/old.png --dir DIR               # one colour
$LOGO trace source/old.png --colors 3 --dir DIR
```

A trace is a template, not a result: it has bumps where circles should be. Read its sizes and places, then build the forms again with `circle`, `arc`, `poly` and `path`. `load("source/old_trace.svg")[2][0]` gives one shape of it, for a part that is truly free-form, such as a signature.

For the letters: `$LOGO fonts --text "Name" --dir DIR` with the likely class, find the nearest, and change single letters. Say so if the original typeface cannot be named.

To compare, put the original beside your concepts when you write to the user, and check that what was to stay is still there.

## Sketches and photos

- **A sketch** shows an idea and its proportions, not its lines. Keep what is deliberate (which part is large, what touches), ignore the wobble. Draw one concept close to it, so that the user finds their idea again, and others that go further.
- **A photo of a place or a product** gives shapes: find two or three that belong only to it, reduce each to under ten shapes.
- **A picture from an image generator** usually has too many details, false letters and uneven lines. Take its one idea and treat it as a sketch. Its letters are always set anew.
- **Reference logos of others** are for tone only. Never trace them.
