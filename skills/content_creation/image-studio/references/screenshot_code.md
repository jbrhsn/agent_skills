# Code, output, tables, series

The text always comes from the file. Never paste code into the page: a retyped line is a changed line.

## Code

| Tag | Effect |
|---|---|
| `data-lines="12-24"` or `"3,12-20"` | only these; a gap row says how many lines are not shown |
| `data-wrap="60"` | breaks longer lines with a ↪ sign, so the letters can be larger |
| `data-lit="15-16"` | these lines stay strong, the others go quiet |
| `data-max="44"` | largest letter size in px; the size otherwise follows the width |
| `data-numbers="off"` | no line numbers; then say which lines in your text |

The letters grow until the longest line fills the width, so **the longest line decides the size**. Leave it out, or wrap. If the box has a fixed height, the lines must fit in that too. Aim for 26 px or more at 1080 px width. Below a readable size the letters stop shrinking, and the report says what runs off the canvas: then show fewer lines.

Marks work on words and lines: `data-on="2 ** attempt"`, `data-on="line 22"`, `data-on="lines 15-18"`, `data-on="wait near line 24"`.

Colour is quiet by default: one ink. Style only what helps: `.tok-key`, `.tok-str`, `.tok-num`, `.tok-com`, `.tok-fn`, `.tok-type`, `.tok-op`. Two or three tones that belong to your page beat a rainbow. Lit lines: `.sc-lit { --lit:#fbe3a6; }`; quiet lines: `.sc-dim { opacity:.45; }`.

Set as `<code>` in your own text only words that stand in the source.

## A change

`<div data-code="new.py" data-old="old.py" data-context="1"></div>` finds the changed lines and the changed words. `data-view="split"` puts them side by side, only for short lines. Style `.sc-del`, `.sc-add`, `.sc-chg`. Beside it, show what the change does, not that it changed.

## Terminal output

`<div data-terminal="run.txt" data-lines="7-10">`. Save the output exactly. The line numbers in an error may not fit the file you were given, when it was changed after the run; `make` compares them and says so. Colours in the file are kept as classes: `.ansi-red`, `.ansi-green` and so on; the typed command is `.sc-cmd`. Show the lines that carry the message and explain them in plain words.

## Tables

`data-cols="Query,After (s)"`, `data-rows="1-5"` or `"Refunds,Sales"`, `data-sort="After (s) down"`, `data-lit="Refunds"` (lights every row that has this value, so `public` lights all public ones), `data-bar="After (s)"`. A private column: leave it out with `data-cols` **and** use the safe copy from `hide`, since the page and its final HTML may be passed on. A line under the table says how many rows are missing; change its words with `data-more`.

`data-bar` draws a bar from zero behind each number and keeps the right end free for the number. Give the column room and set the colour: `.sc-barred { width:42%; --bar:#b7bdca; }` and `.sc-lit .sc-barred { --bar:#9db8ee; }`.

A page with two code blocks needs room: 1350 px hold about 20 lines at 30 px besides a title, 900 px about 13 lines at 26 px, gap rows counted. A small change fits better in one block with `data-old`.

A spreadsheet: save the sheet as CSV first. Numbers you worked out yourself, such as "3 times faster", need the sum checked.

## A series

One page, several pictures. Everything without a step is always there, so nothing jumps.

```html
<div data-code="retry.py" data-lines="16-25" data-lit="16-18|19-21|22-24"></div>
<p data-step="1-1">First ...</p>  <p data-step="2-2">Then ...</p>  <p data-step="3-3">Last ...</p>
```

`data-step="2"` appears at step 2 and stays; `"2-2"` shows only then. It works on marks and labels too. Give changing texts the same place: `.says { display:grid } .says p { grid-area:1 / 1 }`. `SC make page.html --steps` writes one PNG for each step and checks them all. Look at each one.
