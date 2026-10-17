# Image Prompt Template

Copy, fill every bracket, delete unused options. Rules: [image-prompt](../references/image-prompt.md). Ratio and size come from the platform profile §7.

| Platform | Default ratio and size |
|---|---|
| LinkedIn | 4:5 vertical (1080x1350) |
| X | 16:9 landscape (1200x675) |
| Medium cover | ~16:9 landscape (1200x680), subject centred |
| Medium inline | 1400 px wide, any ratio that fits the content |

## Single image

```
PURPOSE: A [LinkedIn / X / Medium] [single image / carousel cover / thread image / article cover]
that supports this claim: "[claim]". It pairs with this hook or title: "[hook or title]".

SUBJECT: [One specific subject, doing a specific thing].

COMPOSITION: [ratio + size from the table above]. Subject positioned [lower two-thirds / left third / centre].
Leave the [top third / right side] plain and empty for a text overlay. Readable at phone size.

STYLE: [One style: flat vector illustration / bold editorial caricature / hand-drawn whiteboard
sketch / paper cut-out collage / isometric 3D / minimal line art / bold typographic poster].
Mood: [one word].

LIGHTING & COLOUR: [Soft even / dramatic side / bright flat] lighting.
Palette: [colour 1], [colour 2], [colour 3].

TEXT: [Exactly "≤6 WORDS" in bold sans-serif, placed at the top centre.]
      OR [No text anywhere in the image.]

CONSTRAINTS: No logos, no brand marks, no watermark, no signature, no extra text,
no real or identifiable people, no copyrighted characters, no stock clichés
(handshakes, lightbulbs, people pointing at screens, glowing brains).
```

## Multi-image style block (LinkedIn carousel, X thread images, Medium inline set)

Reuse verbatim on every image so the set stays consistent.

```
STYLE BLOCK: [style]. Mood: [mood]. [Lighting] lighting. Palette: [c1], [c2], [c3].
[ratio + size from the table above], generous margins, large readable shapes.
No logos, no watermark, no extra text, no real people, no stock clichés.
```

## Per-image prompt (carousel slide, thread image, inline image)

```
IMAGE [n] of [N]. [STYLE BLOCK]
SUBJECT: [what illustrates this image's single idea].
COMPOSITION: [where the subject sits]; leave [area] empty for the headline.
TEXT: No text in the image (headline added in design tool).
```

## Iteration log

| Round | Variable changed | Result |
|---|---|---|
| 1 | — (baseline) | |
| 2 | composition | |
| 3 | style | |
| 4 | colour | |
