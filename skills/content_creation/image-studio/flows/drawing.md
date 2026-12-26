# Drawing Studio

You write a scene as a few plain lines. The program does the light, the materials and the camera. Never write drawing code yourself (a small script that writes the numbers of an object file is fine), and never read the files in `scripts/drawing/engine`.

`DRAW` below means `python3 SKILL/scripts/drawing/draw.py` (`py` on Windows); `SKILL` is the image-studio folder, in which `SKILL.md` lies.

**Where things lie.** Work in a subfolder of the user's project, `drawing/`. The scene, your own `objects/` and the final pictures lie there; previews go to `_work/`. **Going on with work begun before?** `DRAW next` says where things stand.

## Steps

1. **Choose the kind.** Scenery: `back`, `middle`, `front`. Things on a table: `place: desk`. One thing to lay over a slide or video: `place: cutout`. Only a mood behind text: `pattern`.
2. **Find each object:** `DRAW find "coffee mug"`. If nothing fits, read `references/drawing_new-objects.md` and make it. Never use a different object without saying so.
3. **Write `name.txt`**, 3 to 12 lines, only with the words below. **Each word before the colon stands once** (all trees in one `front:` line, all light in one `light:` line); only `object:` may repeat. Use the user's own colours.
4. **Preview:** `DRAW preview name.txt` draws `_work/name/preview.png` in seconds. Fix every line it reports, then **open the picture and look at it**.
5. **Judge it:** Is the subject clear at a glance? Does the mood fit? Is the quiet side empty for text? Is anything cut off or too dark? Change one or two lines and preview again. After three rounds, stop and say what is still wrong.
6. **Final:** `DRAW final name.txt` draws `name.png`. Look at it at full size. Give the user the picture, and say what you could not check.
7. **Stop and wait for the user's yes.** Your own judgement or silence is not a yes. Only after it: `DRAW clean name.txt`. It removes the previews and keeps the picture, the scene and your objects; `--drop other.txt another.txt` also removes versions they did not choose; they want none at all: `DRAW clean --drop name.txt`. Several scenes: name them all. Helper files of your own are still in `_work/`? Add `--all`.

If a preview is not good enough and you do not know why, read `references/drawing_fixing.md`. For more ideas and ready recipes, read `references/drawing_scenes.md`. Read only the guide you need; for a new object that is `references/drawing_new-objects.md`, also when you have read another.

## Words

| Line | Words |
|---|---|
| `size:` | `1920x1080` (default), any width x height |
| `place:` | outdoors, desk, studio (plain backdrop), cutout (see-through) |
| `light:` | day, sunset, dawn, overcast, storm, night, evening, studio; plus from left, from right; plus misty, foggy, clear (no haze in the distance); plus low (the sun just over the horizon, the last light; the ground then lies in shade) |
| `sky:` | clear, few clouds, cloudy, heavy (a closed, dark ceiling of rain cloud, and with `rain` a downpour), stars, moon, rain, snow (also whitens the ground). They combine: `heavy, rain`; `heavy, rain, far` is rain in the distance only. Behind a desk, rain and snow always stay outside. Every night sky has a moon, on the side away from `quiet:` or on the side of `from right` |
| `back:` | mountains, hills, forest, city, none; plus tall, low, near, snowy, rocky, green, autumn |
| `middle:` | lake, sea, meadow, forest, dunes; plus calm, wavy, wide, small, dry, snowy |
| `front:` | pine trees, oak trees, palm trees, grass, flowers, beach; plus left, right, both, tall, small; plus a number of trees |
| `object:` | one name from `find`; plus a colour or `#hex`; plus far left, left, center, right, far right; in front, behind; small, big, huge; `turned 30`; `on books` |
| `wall:` `table:` | a colour; wall also `window`: a real window behind the desk with the `back`, `middle`, `light` and `sky` outside, such as `wall: cream, window`. With `quiet: left` it stands at the right; table also wood, stone, white, dark |
| `pattern:` | soft, spots, grid, waves; with `colors: navy, teal, #ff8800` |
| `look:` | realistic (default), painted, flat |
| `camera:` | high, low; for objects also close, wide. A cutout hardly changes with it: use `turned` on the object |
| `shadow:` | none, for a cutout that hangs or flies (lamp, fan, bird's view); without it a soft shadow lies under the object |
| `quiet:` | left, right, top: the side kept free for text |
| `seed:` | another number gives another mountain, dune, cloud and tree shape: change the number in the same file and preview again, up to three times, when a big dune or hill stands on the quiet side |

One `object:` line per object, at most 9. Ready objects: bicycle, book, books, bottle, box, bulb, camera, candle, clock, coins, gear, key, lamp, laptop, microphone, monitor, mug, notebook, padlock, pencil, phone, plant, rock, server, shelf, vase.

## Three examples

```
light: sunset, from right, misty
back: mountains, tall, snowy
middle: lake, calm
front: pine trees, left, 5
quiet: right
```
```
place: desk
light: evening
object: lamp, teal, left
object: books, navy, center
object: mug, cream, on books
wall: #4d5a68
```
```
place: cutout
size: 1200x1200
object: padlock, gold
```

## What makes it look good

- **By the window, in a room:** `place: desk`, `wall: COLOUR, window` and a `back:`. Without `window` a desk with a `back:` is a table in the open air.
- **A tall or large thing** hides the window: put it at the side.

- One subject, one mood. Two to four objects are enough; put the biggest at the side.
- **Sunset, dawn and evening** look richest. Day is clean and neutral. Put the sun on the side without trees.
- `evening` needs a lamp or candle in the scene, or it is only dark.
- Use at most two strong colours; keep wall and table quiet.
- **Things that hang** (ceiling fan, pendant lamp): build them upside up as they hang, with the rod on top, and write `shadow: none`. **Flat things** (coins, a notebook, a plate): `camera: high`.
- **Tropical places:** `front: palm trees` with `back: hills, green, low` or `none`. The trees on hills are always pines; `low` hills with palms in front hide that best.

## Options for `final`

- `--layers` also saves `-front` and `-back` (scenery, desk) or `-object` and `-shadow` (cutout), for moving them apart in a video tool. In a desk scene `-back` keeps the shadows of the objects, so move the front only a little.
- No browser found? Run `DRAW doctor`; with the user's yes, `python3 SKILL/scripts/shared/browser_setup.py` installs one into the project (about 100 MB). `IMAGE_BROWSER=/path/to/chrome` points to another. If a browser tool is available, use `--serve` and open the printed address with it. Else use `--page` and ask the user to open the `.html`.

## Not possible: say so in one or two sentences

- **People, faces, animals, real brands, readable text in the picture:** offer the nearest scene, a photo, or a prompt for an image generator (`flows/prompt.md`).
- **Video or motion:** this flow gives still pictures and layers; a video tool moves them.
- **Charts, diagrams, slides, logos:** use the flow for that work. This one can give the background.
- A photo is not matched: the result is a clean 3D or painted look.
