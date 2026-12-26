# What should the speaker move?

Contents: [Find it](#find-it) · [Ten patterns](#ten-patterns) · [Make it filmable](#make-it-filmable) · [Weak and strong](#weak-and-strong)

## Find it

Take each hard idea and finish this sentence: **"When I change ___, you can see ___ change, because ___."**

- *When I turn up the flame, you can see the temperature stop at 100, because open water cannot get hotter.*
- *When I add one more layer of paper, you can see the stack pass the house, because it doubles.*

If you cannot finish it, the idea may be a fact, not a relation. Then use a picture, a guess or a reveal. Do not add a slider to a fact.

Good signs: the script says "the more", "depends on", "if", "until", "instead of", "what happens when", "compare", "step by step". Look for the **surprise**: the place where the effect stops, jumps, crosses or reverses. Set the range of the control so that the surprise lies inside it, and start before it.

## Ten patterns

Patterns to bend and combine, not a menu to finish. One strong demo beats five small ones.

| Pattern | For | The speaker |
|---|---|---|
| **1 Cause slider** | one thing drives another | drags; the drawing itself changes |
| **2 Refusal** | limits, saturation | keeps pushing; nothing more happens |
| **3 Guess first** | surprising facts | presses the viewer's guess, waits, then clicks for the answer |
| **4 Two worlds** | with and without | moves one control; both sides react differently |
| **5 Cutaway and camera** | how a thing works inside | clicks; the lid opens, the view flies in |
| **6 Race** | speed, cost, growth | drags time; two things run |
| **7 Build it** | parts, ingredients, layers | drags pieces to their place |
| **8 One, then many** | probability, scale | presses again and again, then runs a thousand |
| **9 Follow one** | pipelines, networks, code | clicks; one packet, coin or cell walks the path |
| **10 Break it** | why a part exists | switches it off; the system fails visibly |

```html
<!-- 1 Cause slider: the object reacts, not only the number -->
<section class="scene" id="lens" data-vars="d=0">
  <svg …><g data-attr="transform: `translate(${d*300} 0)`">…lens…</g><path data-attr="d: `M0 200L${400+d*300} 200L900 ${200-d*160}`"/></svg>

<!-- 2 Refusal --> <b data-text="fmt(Math.min(100, 40+flame*10))"></b>

<!-- 3 Guess first: the answer comes with step 1, whatever was pressed -->
<section class="scene" id="guess" data-vars="pick=0" data-lines="9 | 10">
  <button data-click="pick=1" data-class="on: pick==1; no: step>0">A few hours</button>
  <button data-click="pick=2" data-class="on: pick==2; yes: step>0">Eight minutes</button>

<!-- 4 Two worlds: one value, two pictures -->
<div data-style="height: load*3 + 'px'"></div> <div data-style="height: Math.min(load,40)*3 + 'px'"></div>

<!-- 6 Race: a click starts it, the slider goes back and forth -->
<section class="scene" id="race" data-vars="t=0" data-do="1: to('t', 20, 5000)">
  <g data-attr="transform: `translate(${t*60} 0)`">…</g> <g data-attr="transform: `translate(${t*15} 0)`">…</g>
  <input type="range" min="0" max="20" data-var="t" aria-label="minutes">

<!-- 8 One, then many: buttons call your own function -->
<section class="scene" id="coins" data-vars="heads=0; n=0; toss=k => { for (let i=0;i<k;i++) { n++; heads += Math.random()<.5 } }">
  <button data-click="toss(1)">Toss</button> <button data-click="toss(1000)">1,000 more</button>
  <b data-text="n ? fmt(heads/n*100,1)+'%' : '?'"></b>

<!-- 9 Follow one: a value moves a thing along a path -->
<section class="scene" id="mail" data-vars="k=0" data-do="1: to('k',1,1200); 2: to('k',2,1200)">
  <g data-attr="transform: `translate(${[200,900,1600][Math.floor(k)] + (k%1)*700} 540)`">…envelope…</g>

<!-- 10 Break it --> <button data-click="on = on ? 0 : 1" data-text="on ? 'Remove the cooling' : 'Put it back'"></button>
```

In pattern 8, functions in `data-vars` can change values of the same scene. For many moving things, use `s.loop` and a canvas (`references/slides_stage.md`).

## Make it filmable

A recording is one take of a person who talks. So:

- **It also works by clicking only.** Every demo has a `data-do` that shows the point, so a nervous take still works. The slider is for playing after that.
- **The start position is a calm one**, and the first move already shows something.
- **The effect is far bigger than the control.** Viewers look at the picture, so the picture must change across hundreds of pixels.
- **Slow enough to talk over.** Glides of 0.8 to 2.5 seconds.
- **Safe to overshoot.** At both ends of the range the picture is still right, readable and inside the screen.
- **Label the control in plain words** ("air pressure"), not with a variable name.
- **`data-tip`** tells the speaker what to do and when to pause.
- One control per scene, two at most. With three, nobody watches the picture.

## Weak and strong

| Weak | Strong |
|---|---|
| a slider changes a number in a box | the slider changes the object, and the number sits on it |
| click to flip a card and read a definition | click to take the thing apart |
| tabs with text | the same object under two conditions |
| a quiz at the end about words | a guess before the answer, about something you can see |
| hover effects | anything that a camera would notice |
| an animation that runs by itself for ever | motion that answers the hand |
