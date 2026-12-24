# Custom drawings and motion

First try the storyboard's own layers and moves; they are faster, checked and easy to change. Custom code is for a drawing built from parts that move separately, or a motion with no name in `motion.json`.

All files go in `production/custom/` and belong to one beat, with two digits:

| File | Use |
|---|---|
| `beat_07_gears.html` | what fills the layer `gears` of kind `drawing` in beat 7: SVG or HTML. Fill the box: `<svg viewBox="..." width="100%" height="100%">` |
| `beat_07.js` | extra motion in beat 7 |
| `beat_07.css` | rules for beat 7 only |
| `style.css` | rules for every beat |
| `img_*.png` | pictures only custom code uses, as `assets/img_name.png` |

Use the palette as `var(--color-NAME)` and the fonts as `var(--font-display)` and `var(--font-body)`.

`beat_07.js` holds one function and nothing else:

```js
({ tl, layer, find, at, seconds, W, H, color }) => {
  const wheel = layer("gears").querySelector("#wheel");
  tl.fromTo(wheel, { rotation: 0, transformOrigin: "50% 50%" }, { rotation: 180, duration: 1.2, ease: "power2.inOut" }, at("turns"));
}
```

- `tl` is the GSAP timeline of the whole film. Always give a tween its position as the last value, made with `at`.
- `at(0.5)` is half a second into the beat; `at("turns")` is when that word is spoken; `at("turns", 0.2)` a little later. `seconds` is the length of the beat.
- `layer("name")` is a layer of this beat; `find("css")` finds elements inside the beat. SVG files from `assets/` are in the page as SVG, so their parts can be reached; their ids get the prefix `b7-LAYER-`.
- Move the parts inside a layer, not the layer itself: its place, entrance and exit are run by the storyboard's cues.

## Rules that keep frames right

The renderer jumps to any frame in any order, and the film is refused if a frame differs from the approved clip.

- Motion only through `tl`. No `setTimeout`, `requestAnimationFrame`, CSS animations or transitions, `Date` or `Math.random`.
- Use `fromTo` with both ends written out. For a second tween on the same property add `immediateRender: false`.
- No `repeat: -1`; work out how many repeats fit in `seconds`.
- Nothing from the internet: no links to fonts, scripts or pictures.
- Prefer `x`, `y`, `scale`, `rotation` and `opacity` to `left`, `top`, `width` and `height`.
