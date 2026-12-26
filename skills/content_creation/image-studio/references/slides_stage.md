# The stage: every attribute and the JavaScript side

Contents: [Page](#page) · [Scenes and steps](#scenes-and-steps) · [Appearing](#appearing) · [Live values](#live-values) · [Things to move](#things-to-move) · [Camera, flow, curves, code](#camera-flow-curves-code) · [Between scenes](#between-scenes) · [JavaScript](#javascript) · [Recording keys](#recording-keys) · [Recording a tall page](#recording-a-tall-page) · [Commands](#commands) · [Faults](#faults)

The stage adds behaviour, never a look. Everything is optional, except that scenes sit directly inside `<main id="canvas">`.

## Page

```html
<html lang="en" data-size="1920x1080" data-script="talk.md" data-moves="push" data-keep="bottom-right 420x300 | bottom 120">
```

The stage has a fixed size in px and is scaled to any window. Write positions in those px. `data-keep` names areas that must stay free, for a webcam or subtitles; the check enforces it. `data-clicks="off"`: a click on an empty place no longer moves on. `data-locale="en-US"` changes the number format (default en-IN).

Already set: border-box, no default margins, no list bullets, plain buttons, `svg`/`img`/`canvas` as blocks. `.stack` puts its children on top of each other, for swapping things in one place.

A `<style>` inside a scene is fine, but its rules reach all scenes: use distinct class names. Shared `<defs>` and `<symbol>` go in one `<svg width="0" height="0" style="position:absolute">` at the start of the canvas.

## Scenes and steps

```html
<section class="scene" id="hook" data-lines="1-2 | 3 | 4" data-tip="Turn the knob slowly.">
```

- Step 0 is what shows when the scene opens. Each click is one more step.
- `data-lines` fills the notes window: sentences 1-2 at step 0, 3 at step 1, 4 at step 2. Every script line once, in order.
- No script file: `<aside class="notes"><p>words at step 0</p><p>words at step 1</p></aside>`.
- `data-tip` tells the speaker what to do. Only the notes window shows it.
- The number of steps is found from everything below, also from `step>0` or `step==2` in a live value; `data-steps="3"` sets a minimum.

## Appearing

| Attribute | Does |
|---|---|
| `data-step="2"` | appears at step 2 and stays. `"0-1"`: there from 0 to 1, then goes. `"0-0"`: only at the start, so a headline can be replaced at step 1. |
| `data-fx="pop"` | how: `fade` `pop` `left` `right` `down` `blur` `wipe` `rise` `draw` (lines draw themselves) `grow` (chart bars). Default: a short move up. |
| `data-delay="300"` | waits, in ms |
| `data-stagger="90"` | on a parent: its children follow each other |
| `data-focus="1 3-4"` | bright at these steps, dim when something else has the focus |
| `data-type="40"` | text types itself, 40 characters a second |

These use `opacity`, `translate` and `scale`, so your own `transform` stays free.

## Live values

```html
<section class="scene" id="grow" data-vars="rate=8; years=10; total=(r,y) => 1000*(1+r/100)**y">
  <b data-text="'₹' + fmt(total(rate, years))"></b>
  <div data-style="height: total(rate,years)/20 + 'px'; background: mix('#9cc', '#c30', rate/12)"></div>
  <g data-attr="transform: `rotate(${rate*9})`"></g>
  <p data-show="rate > 10">Above 10 percent</p>
  <div data-class="hot: rate > 10; cold: rate < 3"></div>
```

- `data-vars` holds the values and functions of one scene: `name=value; name=value`. A name must be declared before you use it.
- Anything in JavaScript is allowed in an expression. In HTML, write `&quot;` or use single quotes inside.
- Helpers: `fmt(n, decimals)`, `clamp(v,a,b)`, `lerp(a,b,t)`, `map(v, from1,from2, to1,to2)`, `mix(colour1, colour2, 0..1)`, `step` (the current step), `time` (seconds since the scene opened, for motion), `to(name, value, ms)` (glide), `go('scene', step)`, `next()`, `reset()`.
- `data-do="1: to('rate',12,1500); 2: years=30; to('rate',4)"` runs when that step is reached. `0:` plays when the scene opens.
- `data-text` writes plain text. `data-html` writes markup, for a line break or for shapes made from a value: `<g data-html="Array.from({length: n}, (_, i) => `<circle cx='${i*40}' cy='0' r='16'/>`).join('')"></g>`.
- **A function of your own `<script>`** is not seen by itself. Write it as `function mol(f) { … }` in the head and hand it in: `data-vars="f=0; mol=x => window.mol(x)"`. Then `data-html="mol(f)"` works.
- Leaving a scene resets it. R does too, for a retake.
- `data-style` cannot set `transform` on an element with `data-step` inside an SVG group and expect both: put one on an outer `<g>`.

## Things to move

**A thing in the picture is the best handle.** A sun that is dragged through the sky: an invisible parent over its path, and the drawing inside the handle. `<div style="position:absolute;left:760px;top:300px;width:200px;height:900px"><b data-pull="sun 0 60 y" aria-label="sun height"><svg …></svg></b></div>`. The middle of the handle sits at the value: the parent's bottom edge is the smallest, its top the largest. The check moves it like a slider. Write your own mouse code only when nothing here fits.

**Let go and it comes back:** `data-back="REST SECONDS"` on the handle. Ice pushed under water: `data-pull="high 0 100 y" data-back="80 2"`. Released, it rises to 80, bobs and is calm after about 2 seconds. Leave room beyond REST for the bobbing. Also for a spring, a rubber band, a pendulum.

```html
<input type="range" min="0" max="12" data-var="rate" aria-label="interest rate">   also checkbox, number, select
<div class="track"><b data-pull="level 0 100 y"></b></div>    handle that slides along its parent; y: up is more; leave out y for sideways
<div class="knob" data-turn="heat 0 10"></div>                 knob, turns 270 degrees
<button data-click="pick = 2">B</button>                        any element can have data-click, also inside an SVG
<div data-compare="50"><div>before</div><div>after</div></div>  two layers and a divider; give it a width and height
<b data-drag="iron">Iron</b>  <div data-drop="iron zinc" data-dropped="score++">Metals</div>
```

A slider takes `--accent` (filled part), `--thumb`, `--thumb-edge` and `color` (the rest of the track). Styling your own thumb also works. Give each control an `aria-label`: the notes window lists it. Make targets 60 px or more. Custom areas with their own mouse handling need `data-live-area`, so a click there does not move on. A wrong piece shakes and returns; a right one gets the class `right`, its place `filled`.

## Camera, flow, curves, code

```html
<!-- camera: one .world around the picture; the title outside it stays still -->
<section class="scene" data-cam="1: #valve 2.4; 3: all"> <div class="world"> … </div> <h2>…</h2> </section>

<!-- things that travel along a path: dots, or any shape you put inside. Rate in px per second, live -->
<path id="wire" d="…"/> <g data-flow="#wire" data-count="12" data-rate="amps*40" data-r="7" fill="#fc3"></g>
<g data-flow="#road" data-count="3" data-turned><path d="…a car, pointing right…"/></g>      data-grow="4": like smoke, bigger and fainter

<!-- live curves: x runs along the axis; other names are your values -->
<div style="width:900px;height:500px;font-size:34px;--c1:#c30;--c2:#246" data-plot="1000*(1+rate/100)**x; 1000+rate*10*x"
     data-x="0 30 years" data-y="0 9000 ₹" data-dot="years"></div>

<!-- code: lines light up per step -->
<pre data-code data-mark="1: 1; 2: 3-5">def f(x): …</pre>      colours: .c-key .c-str .c-num .c-fn .c-note
```

With `data-trace` beside `data-dot` the curve is drawn only up to the dot. Use it when the shape of the curve is the surprise: drag or click, and it grows. Without it the end is given away from the start.

Give `data-plot` a width, a height and a font-size. Text beside a camera move belongs outside `.world`, or it grows too. In code, write `&lt;` for `<`.

## Between scenes

`data-moves` on `<html>` for all, `data-move` on a scene for one: `fade` `none` `push` `lift` `zoom` `iris`. Use one for the whole page and one exception at the turning point. `data-morph="pot"` on an element in two neighbouring scenes: it travels and changes shape between them. Strong for one main object.

## JavaScript

For particles, simulations, physics, 3D, anything. No limits; plain canvas or WebGL is welcome.

```html
<script>
Stage.scene('gas', s => {                          // runs each time the scene opens
  const { ctx, w, h } = s.canvas('#box');           // sharp canvas in stage px
  const balls = Array.from({ length: 80 }, () => ({ x: Math.random()*w, y: Math.random()*h, a: Math.random()*7 }));
  s.loop((t, dt) => {                               // every frame while the scene is open
    ctx.clearRect(0, 0, w, h);
    balls.forEach(b => { b.x = (b.x + Math.cos(b.a)*s.vars.heat*40*dt + w) % w; b.y = (b.y + Math.sin(b.a)*s.vars.heat*40*dt + h) % h; ctx.fillRect(b.x, b.y, 12, 12); });
  });
  s.onStep(n => { if (n === 2) s.to('heat', 9, 1500); });
  s.on('#box', 'pointerdown', e => { /* removed again when the scene closes */ });
});
</script>
```

`s` has `el`, `$`, `$$`, `vars` (read and write), `to`, `fmt`, `clamp`, `step`, `loop`, `onStep`, `on`, `canvas`, `still` (true while a picture is taken). Inner HTML is reset when a scene closes, so look elements up inside the function, not outside.

## Recording keys

→ Space click: next · ← back · Shift+arrows: scene · R: restart scene · N: notes window · F: full screen · O: overview · D: pen, C: clear · S: spotlight · P: ring round the mouse · Z: zoom at the mouse · I: flash what can be clicked · H: help. The mouse hides after 2.5 seconds of rest. `--ink-colour` on `html` sets the pen.

## Recording a tall page

The page scales itself to the height of the window and leaves empty sides. So:

- Best: a screen turned upright, or a window as narrow as the stage, then record that window.
- On a normal screen: press F, then record only the stage in the middle (macOS: Shift+Cmd+5, "Record Selected Portion"; OBS: a canvas of 1080x1920 with the source cropped to the stage).
- Sharpness comes from the height of the screen in real pixels. A Retina or 4K screen is enough. On a screen 1080 pixels high the stage is only 607 wide and looks soft when it is enlarged: tell the user before they record.

## Commands

```
st.py script FILE.md      st.py new FILE.html [--script FILE.md] [--size wide|tall|square|4k|WxH]
st.py make FILE.html [--map] [--shots [hook,air.2]] [--check-page]
st.py icons WORD...       st.py fonts      st.py doctor
```

Links into the page: `NAME.final.html#air.2` opens a step, `#sheet` all scenes; add `~still` to freeze motion for a picture. Exit code 0 clean, 1 faults, 2 could not run. Set `IMAGE_BROWSER` to a browser's path if `doctor` finds none.

## Faults

| Report says | Do |
|---|---|
| step n changes nothing | give something `data-step`, `data-focus`, `data-do` or `data-cam` at n, or join the words to the step before |
| using it changes nothing | the value is not used, or is used only at a later step |
| unknown name | declare it in `data-vars` (only values set by a control or click start at 0 by themselves) |
| the tag itself is visible | `data-text` is plain text: use `data-html` |
| words and simple boxes | see "From box to thing" in drawing.md |
| overlap, at the maximum | the thing grows into the text at the end of the slider: limit it with `clamp`, or move the text |
| contrast, only at some values | the ground changes under the text: change the text colour with `data-style` too |
| hidden text stays in the way | elements that leave need a range, `data-step="0-1"` |
| lines unused or twice | correct the numbers in `data-lines` |
| nothing can be used | go back to references/slides_interactions.md |
