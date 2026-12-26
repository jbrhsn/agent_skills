# How to draw a concept

A concept is a short HTML file with what stands on the stage, no `<html>`, `<body>` or `<script>`. The stage is **1280 x 720** (Short: 720 x 1280), and all numbers are its pixels. What comes later in the file lies in front. The first line says the idea and the format (`references/thumbnail_formats.md`):

```html
<!-- idea: a letter with one line marked red, and a calm face beside it; what does the line say? | format: face -->
<div class="ground spot" style="--x:74%; --y:45%"></div>
<img src="img_letter.png" at="60 170 560 520" turn="-6" class="shadow">
<ring at="150 400 380 90" width="14"></ring>
<img src="img_me_calm.png" face="950 300 330" main class="rim">
<p class="words lift" at="50 30 640 130">ONE <b>LINE</b></p>
```

## Placing

| Write | Meaning |
|---|---|
| `at="x y w h"` | left, top, width, height; on every element. A picture is shown whole inside this box; with `class="cover"` it fills the box and is cut (`style="object-position:50% 20%"` chooses the part) |
| `face="x y h"` | only for pictures from `pic` with a face: the middle of the face at x, y, and its height. The rest of the body follows. `pic` prints how large that makes the whole picture |
| `flip`, `turn="-6"` | mirrored; turned by degrees. Do not flip pictures with writing |
| `main` | on the one thing that is seen first, of any kind: picture, `<svg>`, `<div>`, words. Exactly one, at least 45% of the stage high or wide. With a person and a thing it is mostly the person; a small tag is never main. Two states side by side: the group or `<panels>` that holds both |
| `texture` | on things whose letters need not be read, such as a page of a document |
| `<div at="..">` | a group. Things inside with their own `at` count from the group's corner. `at`, `turn`, `shadow` and the like work on every element, `<svg>` too |

A cut-out person who was cut off by the photo's edge must reach the edge of the stage: enlarge or lower them until the body leaves the picture at the bottom. A face of 300 to 350 px is large, 250 leaves room for a thing beside it.

## Words

`<p class="words" at="x y w h">FIRST LINE<br>SECOND</p>` grows until it fills its box, so you never set a size. The box decides: a flat wide box for one line, a higher one for two; keep lines about equally long. If words come out too small, use fewer words or a larger box: letters under 70 px cannot be read in the small list, and `make` says so. **Keep words, prices and faces out of the corner at the bottom right, from x 950 and y 560 on:** there YouTube lays the running time.

- Inside: `<b>` accent colour, `<i>` alarm colour, `<mark>` on a plate in the accent colour with black or white letters, whichever can be read, `<mark class="brush">` a white stroke of paint behind one word, `<small>` half size.
- `align="left|center|right"` (left if you say nothing), `stand="top|middle|bottom"` (middle), `font="Anton"`, `max="180"` as the largest size.
- `class="words lift"` soft shadow, for photos; `outline` a dark edge (`style="--edge:.14em; --edge-colour:#fff"`); `hand` handwriting. Most of the time none is needed.
- Typefaces: heavy `Montserrat`, `Archivo` (also narrow, `style="font-stretch:75%"`), `Inter`, `Poppins`, `Bricolage Grotesque`, `Unbounded`; narrow and tall `Anton`, `Bebas Neue`, `Big Shoulders`; elegant `Playfair Display`, `Gloock`, `Instrument Serif`; playful `Fredoka`, `Baloo Chettan 2`, `Bangers`; by hand `Permanent Marker`, `Caveat`; code `JetBrains Mono`; `Anek Malayalam`, `Anek Tamil`, `Anek Devanagari`.
- Another colour for one line: `style="color:#12372A"`.
- One typeface for one thumbnail. The channel's, if it has one.

A tag or button: `<div class="tag" at=".." style="--size:80px">₹499</div>`.

## Grounds and light

`<div class="ground"></div>` alone is the ground colour. With it:

| Class | Look | Settings in `style` |
|---|---|---|
| `spot` | light behind the main thing | `--x --y` its place, `--light` its colour, `--r` its size |
| `split` | two colours, slanted | `--cut:46%`, `--angle:97deg`, `--second` |
| `rays`, `gridlines` | quiet pattern | `--x --y --light` |

A photo as the ground: `<img src=".." at="-20 -20 1320 760" class="cover far">`; `far` is blurred and darker (a little larger than the stage, as its edges fade), `dim` only darker. Over it `<div class="shade" style="--angle:90deg; --to:65%"></div>` darkens the side where words stand (90deg: left, 270deg: right, 0deg: bottom), `<div class="vignette"></div>` the edges. `<div class="grain"></div>` as the last ground layer gives plain colours and drawings a printed surface (`--much:.16`). Choose `--light` yourself: a lighter, slightly warmer tone of the ground; a mix with a far colour turns muddy.

**No colours given?** Take one of these sets, the one that is missing on the study sheet:

| Mood | `ground` | `ink` | `accent` |
|---|---|---|---|
| calm, light | `#F6F4EF` | `#14161C` | `#E2472F` |
| light, friendly | `#CFE6F7` | `#12263F` | `#E8452C` |
| serious | `#10224F` | `#FFFFFF` | `#FFD23F` |
| natural | `#0F3B2D` | `#FFF6E6` | `#F7B733` |
| warm, food | `#4A2818` | `#FFF4E2` | `#FFC45A` |
| playful, tech | `#2B1259` | `#FFFFFF` | `#FF85DC` |
| loud | `#CF321D` | `#FFFFFF` | `#FFE14D` |

For pictures: `shadow`, `glow`, `rim` (a thin white line around a cut-out; `--halo` its colour, `--e` its width), `grey`. Put the light of the ground on the side from which the person is lit. `rim` on a dark or coloured ground, `shadow` on a light one. Turn a panel into depth with `pull-left` or `pull-right`.

## A person

The person stands where the photo's face shall be:

```html
<img src="img_me.png" face="960 310 250" main class="rim">
```

**A drawn character** (comic, anime, mascot) has a face too, but `make` does not recognise it: keep words off its eyes and mouth yourself. In a concept a picture is written by its bare name, without `pictures/`.

**No photo yet?** `<mannequin pose="point" face="960 310 250" main class="rim"></mannequin>` holds the place, so that you can build the arrangement and the user sees which photo is needed. When the photo is there, replace the tag by the `<img>` and keep the three numbers. Poses: `calm`, `point` (to the left; `flip` for right), `think`, `hold` (lay the thing over the hands, later in the file), `shrug`, `back`. With `face="x y h"` the fingertip of `point` lies at x - 3.6h, y + 1.1h, and the hands of `hold` at y + 2.2h: put the edge of the thing there, not its middle, so that nothing important is covered. So `hold` and `point` need a face of about 200 or less; with a larger one the hands leave the stage. The shoulders begin at y + 0.9h and reach 1.3h to each side; things beside the person stay clear of them or lie plainly in front. The mannequin is never part of a finished thumbnail: `make` reminds you, `export` stops.

**The user's own work** (designs, a finished dish, their program, their first try) that you do not have yet gets the word `stand-in` on the tag of what you drew for it: `<svg stand-in at=..>`. `export` stops there too. The same for a free photo that plays *their* particular thing, such as the clock they bought with its price on it. A drawing or a photo that only explains an idea needs none.

## A channel that draws with a pen

Then none of the shading below: a light, warm ground such as `#F6F4EF`, every shape with the same dark outline (`stroke-width` 9 to 12, round ends), flat fills in two or three colours, white inside. Without colours of their own: ink `#16171c`, one calm fill such as `#1f9d55` or `#3b6fd1`, alarm `#d93427`. Letters by hand: `--display:'Permanent Marker'` with `style="font-weight:400"` on the words, or they are thickened artificially. People are `<stick>` figures, at least 380 px high when they matter (one is enough on a Short); a figure under 200 px only decorates, leave it out. Look at every figure and thing at full size: `make` does not see that a line crosses a face or a hand misses its thing. One thing in the alarm colour. Real things keep their outline drawing; no photos beside them. Draw a scene in which something happens between two figures or a figure and a thing (`assets/thumbnail/formats/drawn.html`), not a figure with a prop.

## Ready-made parts

All take `at`, `turn`, `class`, `main`; write the closing tag. The files in `assets/thumbnail/formats/` use most of them.

| Write | It is |
|---|---|
| `<panels at="0 0 1280 720" labels="$19\|$549" vs="VS" slant="80">` two to five children `</panels>` | slanted panels side by side; `main` goes on `<panels>` itself; one child each, `<img>` or `<svg>`, which fills its panel and is cut at its sides: draw the thing over at least three quarters of the `viewBox`. `main-one="2"` makes that one larger; `low` puts the labels at the bottom, where the last one meets the running time. Colours: `style="--panel:#1262b3; --panel-2:#c23a16"` |
| `<tiers at=".."><row name="S">` pictures `</row>` .. `</tiers>` | a ranking of 3 to 5 rows |
| `<chat at="60 60 1160 560" main><say me>Don’t say “YES”</say><say><img src="logo_x.png">Too easy…</say></chat>` | two or three large bubbles, `me` at the right in the accent colour; a picture in a `<say>` stands left of it and shows who speaks. Write figures as the source does ("39 dollars", not "$39"). `style="--bubble:#f2562b; --bubble-ink:#fff"` |
| `<div class="board" at="230 330 820 340" turn="-2"><p class="words hand" at=..>` | a piece of cardboard, for a sign |
| `<window kind="terminal" title="agent" at=".."><p class="words">two short lines</p></window>` | a program window; `kind="app"` is white |
| `<question at=".." text="Delete everything?" buttons="Cancel \| !Delete"></question>` | a dialog box; `!` the button that counts |
| `<phone at=".."><say>Is it you?</say><say me>Yes</say></phone>` | a phone with a chat, or with an `<img>` as its screen. At least 380 wide, or the chat is only decoration: then `texture` |
| `<trend at=".." points="2 4 3 9 1" style="color:var(--alarm)"></trend>` | a line without axes. Only the direction and steps the video's data have |
| `<dots at=".." count="1000" lit="14" free="140 200 300 200" style="color:#444a5c"></dots>` | exactly so many dots, exactly so many of them lit in the accent colour: a share made visible. Up to 24 stand in even rows, the lit ones first ("6 of 8"); more are scattered. `free` (counted from its corner) stays empty for words |
| `<trail points="130,590 330,430 740,300" gap="1010,250" ring="130" main></trail>` | a way from clue to clue that ends at an empty ring. Pixels of the stage; `ring` is its radius, and the last point stays well outside it. Put the things that stand on its points into one `<div at="0 0 1280 720">` after it |
| `<fan at="30 200 800 480" note="357K views">` two to five results `</fan>` | finished things as a curved wall; `kind="pile"` lays them over each other like cards. `<img>` or `<svg>`, upright pictures fit best; `note` is a dark label at the bottom |
| `<flow at="60 262 1160 300" steps="COPY\|UNDO\|SAFE" hot="2">` one picture for each box, or none `</flow>` | two to four boxes with arrows between, `hot` in the accent colour; `down` stacks them (Short). With three boxes at most 5 letters each, or they come out too small. `style="--node:#fff; color:#8fa3c8"`: the boxes, the arrows |
| `<sum at=".." names="Camera\|Phone">` two or three pictures `</sum>` | this + that; `sign="="` or `"→"` for another sign |
| `<sticker at="60 36 560 134" turn="-2">ONE PHONE</sticker>` | words on a label in the accent colour; the letters come out at about half its height, so make it 150 high or more |
| `<silhouette kind="walk" at=".." style="color:#ff4326"></silhouette>` | one shape without a face: `walk` (to the right), `stand`, `head` (from the side, to the right). `poster.html` shows how it changes colour at a border |
| `<stick pose="sit" mood="tired" at="20 30 200 300"></stick>` | a pen-drawn figure in the colour of its text: `stand`, `walk`, `sad`, `cheer`, `point`, `hold`, `think`, `sit`, `phone`; its face with `mood`: `calm`, `smile`, `sad`, `angry`, `shock`, `sly`, `tired`. Give it a box of 2 to 3, such as 260 x 390. In `hold` the raised hand is then at 93% of the box's width and 39% of its height: put the thing there. `sit` brings its own stool. For channels that draw |

A screen, dialog or chat made this way is a picture of an idea. If the video shows a real one, take the real one; never make up a message, a result or a document that is meant to look like evidence.

## Things

- `<div class="card" at=".."><img src=".."></div>`: a rounded panel with a shadow, for a screen or a photo. A picture directly in it fills it by itself; `style="object-position:50% 0"` chooses the part. Rows of cards go into one `<div>`.
- `<repeat at="0 220 1280 500" across="12" down="5" gap="14" skip="7,3"><svg viewBox="0 0 80 80">..</svg></repeat>`: one cell many times, for calendars, crowds and patterns; `skip` leaves places empty (column,row, counted from 1; several with a space between).
- `<arrow from="450 330" to="770 330" bend="-.4" width="26">`, `<ring at=..>`, `<cross at=..>`, `<tick at=..>`, all with a closing tag, in the accent colour or `style="color:#e2341d"`. At most one arrow. Inside a turned element they turn with it; inside a `<div at>` they count from its corner.
- **Drawn things** as SVG in the file, `<svg at=".." viewBox="..">` (shown whole and centred in its box; give both the same proportions). Draw the way of the examples: big simple bodies, three tones for each (base, light, shade) or a `<linearGradient>` from light to shade, one highlight, a soft shadow where it touches the ground, round corners, no thin lines (under 8 px they vanish). Letters on a thing, such as a clock or a sign: a `<p class="words">` in a box clearly smaller than its face, laid over it, not `<text>`. Draw what has a clear outline: a jar, a tag, a lock, a chart, a door. A drawing may stand for the user's own worn or broken thing, if it shows no more damage than they tell of. Do not draw real persons, hands or animals in detail; take a photo, or for persons the mannequin until it is there; plain finger or arm shapes that only hold something are fine. A cable, rope or road is one `<path>` drawn twice, first thick and dark, then thinner in its colour, with `stroke-linecap="round"`; for an over-and-under crossing draw the upper piece again on top.
- Any other CSS works too, and each file may have its own `<style>`. To give one option other colours: `<style>#stage { --ground:#0f3d2e; --accent:#ffd23f; --on-accent:#111 }</style>`.
- Colours by name: `var(--ground)`, `--ink`, `--accent`, `--on-accent`, `--alarm`, `--good`.

## Photos that look made for it

1. Cut out (`--cut`), then a new ground: a plain colour, a `spot`, or the video's own scene with `far`.
2. The same light: a photo with light from the left stands on a ground that is lighter at the left.
3. One overlap: the shoulder in front of the thing, or the head in front of a word whose letters stay readable.
4. `style="filter:contrast(1.08) saturate(1.1)"` lifts a flat webcam picture; more looks cheap. Replace the filter classes then, as only one `filter` counts for an element; wrap it in a `<div>` for both.
5. A picture may be drawn up to about 1.2 times as wide as it has pixels; `CHECK` tells you beyond that. Frames of a 720p video are soft as the main thing: take a crop that is large in the frame, use it small, or ask for the original.

## What `make` measures

Words: size, contrast against what is really behind them, running out, lying on each other, on a face, behind something or under the running time; their number; repeating the title; sentences in quotation marks and numbers that are not in `source/` (only those in words, not those inside pictures: read these yourself). Pictures: missing, too soft, cut edge in sight. The main thing: marked, large enough. Options: too much alike. Drawings are not judged: whether words touch one, or one is cut by the edge, you must see yourself. Nor can it measure whether it is interesting. That is your work.
