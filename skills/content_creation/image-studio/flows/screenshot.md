# Screenshot and Code Studio

The outcome: one picture of a real thing, in which a stranger sees the point within three seconds.

The program finds, measures, hides and checks. You decide the point, what to leave out, the words and the look. You never type coordinates by guessing and never retype code.

## Four firm rules

1. **The source stays true.** Never invent, retype or change what a screenshot, code, output or number says. No fake screens, chats, payments, reviews or results, also not "as an example" when they would pass as real. If something was cut out, the picture shows it. **No output yet? Then there is none to show:** run the program if you can and may, ask for the real output, or show only the code. Do not write the output that it "would" print. Your own words claim only what the source shows or the user said: put your finger on the words that prove each sentence. "+612, down 3%" means fewer new ones than last time; it does not mean that the total fell.
2. **Private details are covered with solid bars before anything else.** Never blur: blur can be undone.
3. **The original file is never changed.** Every result gets a new name.
4. **Nothing leaves the computer.** No online tools, no remote fonts or pictures.

If the user asks for something that breaks rule 1, say so in one sentence and offer the honest way: their real screen, a clearly marked mock-up from a design tool, or a text explanation.

## Workflow

`SC` below means `python3 FOLDER/scripts/screenshot/sc.py`, where FOLDER is the image-studio folder, in which `SKILL.md` lies.

**Where things lie.** Work in a subfolder of the user's project named after the product, `screenshots/`. Beside the page lie only the page, its notes and the final files; everything on the way is in `_work/`, also your own crops and tests. **Going on with work begun before?** `SC next` says where things stand and what comes next.

### 1. Find the point

Write one sentence the viewer should take away. "The settings page" is a topic. "This button deletes every board" is a point. One picture, one point. If the user gave a source without a point, look at it and choose the most useful one; say which you chose.

Size, if the user named none: post `portrait` 1080x1350, video `wide` 1920x1080, article or blog `article` 1600x900.

### 2. Look at the source

- **Screenshot:** open it with your own eyes, then `SC look shot.png`. It lists the words, where they are, the private details, and how wide a crop may be.
- **Code, output, table:** read the file. Pasted text goes into a file first, exactly as given: `.py`, `.sql`, `.txt` for terminal output, `.csv` for tables.

"The text reader is not installed": run `SC setup --check`, tell the user what it needs and where it goes, and run `SC setup` when they agree.

### 3. Hide what is private

```bash
SC hide shot.png --also "Asha Example"      # writes shot.safe.png; works for code and text files too
```

The safe copy lies beside the original. Mails, phone numbers, cards, UPI, Aadhaar, PAN, keys, passwords, and user names in terminal prompts and paths are found for you. **Names, faces, addresses, order numbers, balances, customer names and browser tabs are not:** look, and add each with `--also "WORDS"` or `--box X Y W H`. Open the safe copy and look at every bar: the whole word covered. A bar may reach a little into its neighbour; that is safer than a letter that still shows. From here on use only the safe copy. More in [references/screenshot_privacy.md](references/screenshot_privacy.md).

### 4. Choose what to show

Most of a screenshot is noise. Keep the part around the point and make it large: the source takes at least a third of the canvas. Keep what tells the viewer where they are, such as the name of the row or the title of the panel. A wide row with its name at one end and the value at the other: `data-crop="public-assets || Public"` keeps both ends and leaves the middle out with a visible tear. Show 6 to 16 lines of code, not the file. Show the columns that prove the point.

| The point is | Build |
|---|---|
| Here, this place | Close crop, one box or loop, a short label |
| Where in this big screen | Overview plus magnified detail (`data-link`) |
| It changed | Before and after, same crop, same size (`data-pair`) |
| Do this, then that | Numbered marks, or a series with `data-step` |
| Why this code works | The lines that matter lit, one sentence for each step |
| What was fixed | Code comparison (`data-old`) |
| What the error says | The two lines that matter from the output, explained in plain words. With the code beside it: three marks at most, the strongest on the line to change, and the corrected line as `<code>` in your words |
| One value stands out | Short table, sorted, one row lit, bars if useful |

### 5. Make the page

```bash
SC new post.html shot.safe.png --size portrait
```

Name the page after its point, not after the screenshot: the picture gets the name of the page.

**Several pictures for one post or guide** are a set: `new` draws a look by chance each time, so take the look of the first page for all, with the same ground, letters, mark colour and margins. Only the layout may differ.

You get a page with the source and a layout in it, a look to start from, and the paths of six finished examples. **Open the nearest example, `.png` and `.html`, before you write.** Take its level of finish, never its layout or colours.

Then write ordinary HTML and CSS. Keep the parts in the column or grid that the page has; a title, a source or a text with fixed `top` numbers ends up on top of another. These tags do the exact work:

```html
<div id="s" data-shot="shot.safe.png" data-crop="Danger zone | Delete account">     <!-- crop around these words -->
  <i data-on="Delete account" data-mark="box arrow">Removes every board</i>          <!-- mark and label, placed for you -->
</div>
<p data-on="Save" data-in="#s" data-mark="box arrow">A label outside the picture</p>
<div data-code="app.py" data-lines="12-24" data-lit="15-16" data-wrap="60"></div>
<div data-code="new.py" data-old="old.py"></div>
<div data-terminal="run.txt" data-lines="7-10"></div>
<div data-table="times.csv" data-cols="Query,After (s)" data-sort="After (s) down" data-lit="Refunds" data-bar="After (s)"></div>
```

Marks: `box`, `loop`, `arrow`, `number`, `underline`, `fill`, `bar`, `spotlight`. Never give a picture a height; it follows. Read [references/screenshot_marks.md](references/screenshot_marks.md) for screenshots and [references/screenshot_code.md](references/screenshot_code.md) for code, output, tables and series. They are short. The decisions behind the six examples: [references/screenshot_examples.md](references/screenshot_examples.md).

**Decide the look before any CSS.** Use the look that `new` printed: its ground, letters and layout. Write one line: the exact ground colour and why it fits this subject, the letters, one mark colour that appears nowhere else. Undecided work becomes one of two pictures that everybody has seen: cream paper with black Archivo and one red, or a dark navy or purple gradient with a floating window and three coloured dots. Make neither. [references/screenshot_look.md](references/screenshot_look.md) helps to choose.

Words: the title says the point, not the topic. A label has at most six words and says what the viewer cannot see: on a button "Delete account", write "Removes every board", not "Delete here". Nothing to add? Leave the label empty; the mark is enough. Delete any text that repeats the picture.

### 6. Check and fix

```bash
SC make post.html            # post.png, post.final.html and a report
SC make post.html --steps    # a series: post-1.png, post-2.png ...
```

Fix every **ERROR**. **NOTES** are questions; keep what is deliberate. Then open every PNG and ask:

1. Do I see the point first, at arm's length?
2. Does each mark sit exactly on its target, and touch no other word?
3. Is every word in the source readable on a phone?
4. Is any name, face or private detail still showing?
5. Cream paper, or could this be the look of any other post? Then change the look, not the pixels.
6. Is there a large area that does nothing? Enlarge the source to fill it.
7. Is every sentence true according to the source?

Fix the weakest answer and make again. Three rounds are enough; the same fault twice means a different approach: a closer crop, fewer words, a label outside.

Stopped because no browser starts here? `SC setup` installs one with the text reader; `IMAGE_BROWSER=/path/to/chrome` points to another. Still none: `SC make post.html --check-page` writes a page for any other browser tool and prints how to read its report. If there is no browser tool either, deliver the HTML and say that nobody has seen it.

### 7. Deliver

Give the PNG files. Say in one or two lines what the point is, what you covered, what you cut away, and anything not checked. Ask the user to look once for names or faces before posting.

**Then stop and wait for the user's yes.** Show the final files and ask whether this is the version they want. Your own judgement or silence is not a yes. Changes wanted: change the page and `make` again. Only after the yes:

```bash
SC clean NAME.html                       # removes _work/, keeps the pictures, the page and the safe copy
SC clean NAME.html --drop OTHER.html     # also removes a version they did not choose; none wanted: clean --drop NAME.html
```

Helper scripts, crops or tests of your own still in `_work/`? Add `--all`. It refuses while something is unfinished or out of date, and says what to do. Tell the user in one line what was removed.

