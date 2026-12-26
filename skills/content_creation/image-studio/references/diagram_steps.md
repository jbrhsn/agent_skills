# Step by step

Contents: [From the facts list](#from-the-facts-list) · [By hand](#by-hand) · [The sentence](#the-sentence) · [Movement](#movement) · [What you get](#what-you-get) · [Into a slides page](#into-a-slides-page)

Steps help when order matters or when everything at once is too much. One new idea in each step, three to seven steps, one spoken sentence for each. Place everything for the finished picture first; steps only hide and light up, so nothing jumps.

## From the facts list

```
step 1: phone, phone > upi "The phone sends the request."
step 2: upi > bank         "The bank checks the PIN."
```

That is enough. On `<html>` choose how:

| | Effect | Good for |
|---|---|---|
| `data-steps="build"` (default) | things and lines appear when first named, and stay | processes, systems |
| `data-steps="focus"` | everything is there; what the step names is bright, the rest pale | naming the parts of an object, a known picture |
| `data-steps="off"` | still picture only | |

**A cutaway that is explained step by step** (how a stove heats) is a process: `build`, with all parts named in step 1, since a tagged part stays hidden until a step names it. Lines, glow and labels then come one by one.

In a step series the new thing should win: brighter, larger or in the one strong colour, and the rest calm. `focus` does that by itself; with `build` style `.dg-lit`.

## By hand

On any element, your own scenery too: `data-step="2"` appears at 2 and stays, `"2-3"` leaves after 3, `"1-1"` only at 1. `data-focus="1 3-4"` is bright then. A tag you write wins over the list. Style with `.dg-off`, `.dg-dim`, `.dg-lit`, or `html[data-now="3"] .door { … }`.

## The sentence

`<p data-caption>` shows it. Give it a free band that fits the longest sentence in two lines; the check tries every step. `data-caption="How it all fits"` is shown on the still picture. Without this element the picture has no sentences, which suits a speaker.

Sentences are spoken: short, one verb, no list. Together they answer the question.

## Movement

- `data-flow` on a link: dots travel in the direction of the arrow. One or two lines, not all.
- CSS animation for something that really moves: steam, a wheel, a level. Slow, and it must also make sense when it stands still, because the PNG does.

## What you get

`make` writes `NAME.png` (everything), `NAME.step-01.png` and so on (exactly aligned, for a video or a carousel), and `NAME.final.html`. In the page: click, space or arrow keys go on, a click on the left quarter goes back, `a` shows all. `#step=2` opens at a step, `#still` stops all movement.

## Into a slides page

`dg.py scene NAME.html` writes the diagram as one `<section class="scene">`. Paste it into the page. Its first step is the opening picture there, so step 2 becomes click 1. Set `data-lines` to the line numbers of the script.
