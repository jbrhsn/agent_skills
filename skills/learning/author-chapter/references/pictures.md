# Visuals

You describe, the script draws: `chapter.py draw FOLDER`. It places labels where nothing lies in the way, and names what does not fit. All kinds at a glance: `assets/kinds.png`. Open it once.

## Which kind?

| The reader should see | Kind |
|---|---|
| Who does what to whom, a place, an accident, a comparison beside the real thing | `scene` |
| The wrong idea beside the right one, before and after | two `panels`, usually two scenes or two pages |
| Where a value falls, which limit it crosses, what moves it | `scale` |
| How a result comes together from plus and minus | `sum` |
| Which is larger, and by how much | `bars` |
| Distances, circles that meet, directions, a course over time | `plane` |
| A text, form, table or program: what is wrong in it, where it is cut | `page` |
| How words land with the other person | `talk` |
| Many cases at a glance, hit or miss | `grid` |
| When something happens, who knew what at which time | `timeline` |
| Questions asked in a fixed order, each with a way out | `ladder` |
| Steps in order, or words to remember that have no common place | `steps` |

`steps` and `ladder` are cards with words: together at most half of your visuals. Is a picture only sentences in boxes? Then find the scene, the scale or the place behind it.

## Every visual

```json
{"name": "wind-not-heat", "in": "learning.md",
 "shows": "that moving air passes the wall and heat does not",
 "alt": "Left: Ada turns up the heating and the shirt stays wet. Right: wind reaches the shirt past a wall and dries it.",
 "title": "What dries the shirt?",
 "panels": [ {"title": "What she thinks", "mood": "wrong", "caption": "...", "scene": {...}},
             {"title": "What happens", "mood": "right", "caption": "...", "scene": {...}} ],
 "note": "One line under the picture"}
```

- **Show the difference, not only the state**: the case that works beside the case that fails, before beside after.
- `panels`: one to three side by side; `"stack": true` puts them under each other. With only one, write its kind directly beside `title`.
- `mood` wrong or right colours a panel. Colours: red, green, blue, amber, purple, grey, ink. One meaning for each colour in the whole module.
- What the title or `alt` promises is drawn: "four replies" are four. Words in quotation marks in `alt` stand in the picture.
- Two people are two different figures. Things are large enough to fill the scene: `size` 1.5 to 2 in a low `height` instead of small figures under an empty sky.
- Before a task: the picture and its `alt` do not give the answer away.
- Short words: labels up to four, captions up to eight. The explanation belongs into the text.
- In the text: `![the alt text](visuals/wind-not-heat.svg)`.

## The kinds

**scene.** `at` is [across, up], both 0 to 100, or [across, "ground"]. `size` 1 is small, 1.6 a person standing in front, 0.7 far away. `back`: plain, sky, night, room, street, water. A thing can have `label`, `says`, `color`, `flip`, `fade`, `crossed`, `sends` (down, up, left, right: waves), `behind` (background, other things may cover it), `on` (stands on another thing). Two of the same object need a `name` each. Arrows: `label`, `color`, `style` dashed, `both`, **`blocked_by`** (stops at a thing with a cross), **`via`** (bounces off a thing: put it behind the goal or far to the side, or the way hardly bends). `height` 250 is usual.

```json
"scene": {"back": "sky", "height": 250,
  "things": [{"is": "wind-face", "name": "wind", "at": [18, 56]},
             {"is": "brick", "name": "wall", "at": [50, "ground"], "size": 1.3, "label": "wall"},
             {"is": "sun", "at": [14, 88]},
             {"is": "t-shirt", "name": "shirt", "at": [82, 62], "label": "dry shirt"}],
  "arrows": [{"from": "wind", "to": "shirt", "label": "takes water along", "color": "blue"},
             {"from": "sun", "to": "shirt", "color": "red", "blocked_by": "wall"}]}
```

Objects are found with `chapter.py things WORD WORD ...`: about 1,400, such as person-standing, person-walking, woman-standing, office-worker, thinking-face, mobile-phone, laptop, house, office-building, bicycle, envelope, locked, fire, droplet, scissors, magnifying-glass-tilted-left, warning. Not there: `{"is": "card", "word": "Pump"}`, `{"is": "page"}` a sheet of paper, `{"is": "dot"}`.

**scale.** To scale. `bands` go up to their `to`; `marks` are single values; `moves` an arrow from one to another.

```json
"scale": {"from": 0, "to": 100, "unit": "grams of coffee per litre",
  "bands": [{"to": 50, "label": "weak", "color": "blue"}, {"to": 70, "label": "good", "color": "green"}, {"to": 100, "label": "bitter", "color": "red"}],
  "marks": [{"at": 46, "label": "her usual spoon"}, {"at": 62, "label": "two spoons more", "color": "green"}], "moves": [{"from": 46, "to": 62}]}
```

**sum.** Parts one after the other; the script checks `result`. `zones` colour the ranges in which the result can fall.

```json
"sum": [{"label": "wages", "value": 9}, {"label": "tips", "value": 3}, {"label": "rent", "value": -7}], "result": 5, "result_label": "left",
"zones": [{"from": 0, "label": "tight", "color": "red"}, {"from": 4, "label": "fine", "color": "amber"}, {"from": 8, "label": "easy", "color": "green"}]
```

**bars.** `"bars": [{"label": "Shower", "value": 60}, {"label": "Bath", "value": 150, "color": "red"}], "unit": "litres"`

**plane.** Also for a posed figure, a machine or furniture: `lines` from joint to joint, a ring as the head, the same figure right beside wrong. Heights of people or things are compared as figures, not as `bars`. True distances; `x` and `y` must reach far enough for every ring. `on` checks that a point really lies on the rings: calculate the radius first. `lines` go between points or [x, y] and can have `arrow` and `label`; `areas` are filled rectangles, for water, rooms or a cut through something (see the lock in `assets/example/visuals/plan.json`); `curves` go `through` points; `angles` mark a turn, `{"at": "O", "from": "A", "to": "B"}`; `grid` or `axes` with `x_name`, `y_name`. A point can be an object: `"is": "house"`.

```json
"plane": {"x": [0, 20], "y": [0, 14], "grid": true,
  "points": [{"name": "tap", "at": [6, 7]}, {"name": "sprinkler", "at": [12, 7]}, {"name": "rose", "at": [9, 11], "on": ["tap", "sprinkler"], "color": "red", "label": "wet from both"}],
  "rings": [{"around": "tap", "r": 5}, {"around": "sprinkler", "r": 5}]}
```

**page.** Short cells: a table of three columns takes about ten letters in each. Lines from top to bottom: `heading`, `text`, `row` (the first row of a table is its head), `grey` (so many lines of unreadable text), `cut` (scissors, with a word or true). `mark` highlights, `color` colours.

```json
"page": [{"heading": "Swimming course"}, {"row": ["Child", "Level"]}, {"row": ["Ada", "?"], "mark": true}, {"cut": "hand this in"}, {"text": "Bring a towel."}, {"grey": 2}]
```

**talk.** `who` is an object (`man-standing`, `old-woman`, `office-worker`...), `name` the person; two people never have the same figure. `"talk": [{"who": "farmer", "name": "Mia", "says": "Water it regularly.", "color": "red", "note": "he can't act on that"}, {"who": "student", "name": "Joe", "says": "So every day?"}]`

**grid.** Cells are ok, bad, empty, or a short text. `highlight` counts columns, `highlight_rows` rows.

```json
"grid": {"columns": ["1st try", "2nd try"], "rows": ["Ada", "Ben"], "cells": [["bad", "ok"], ["bad", "4 min"]], "highlight": [2]}
```

**timeline.** `"timeline": [{"when": "Monday", "what": "dough is mixed", "thing": "bread"}, {"when": "Tuesday", "what": "it rests"}], "zones": [{"from": 1, "to": 1, "label": "work"}]` (zones count events)

**ladder.** `"ladder": [{"ask": "Is anyone hurt?", "exit_if": "yes", "exit": "Call for help", "color": "red", "else": "no"}, {"ask": "Is the water running?", "exit_if": "yes", "exit": "Turn the main tap", "else": "no"}], "end": "Now mop"`

**steps.** Two to five cards. Each has a `thing`, or better a small drawing: `draw` with a `scene` (two or three things, no labels), a `plane` or a `page`. The picture to remember needs at least two drawn cards: the thing itself in each state, as in the lock in `assets/example/visuals/plan.json`. No object twice. `color` colours a card; a card called Red is red by itself. `"arrows": false` for things without an order, `loop` for a circle, `groups` for brackets below.

```json
"steps": [{"thing": "droplet", "word": "Wet", "line": "fresh cold water"},
  {"word": "Heat", "line": "just under boiling", "draw": {"scene": {"things": [{"is": "fire", "at": [50, 22]}, {"is": "teapot", "at": [50, 68]}]}}}, {"thing": "leaf-fluttering-in-wind", "word": "Steep", "line": "three minutes"}],
"groups": [{"from": 1, "to": 2, "label": "before the leaves"}]
```

## Your own SVG

Only where no kind fits, such as a drawing of a machine. Try a simpler picture first: most machines can be shown as a `plane`. Still not enough? Check whether an available skill draws diagrams or illustrations, and ask it for one SVG file with what the picture must show, the people, numbers and colours of the module, and the format below. None available: draw it yourself, as simply as the idea allows.

Save it as `visuals/NAME.svg` and set `"own_svg": true` in the plan; name, in, shows and alt stay. Width 760 in the `viewBox`, text at least 14, a background of its own. The same check looks for overlaps, lines through words and cut-off text.
