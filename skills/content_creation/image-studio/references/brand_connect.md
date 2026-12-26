# Using the folder

## Pages: slides, infographics, carousels

```html
<link rel="stylesheet" href="brand/brand.css">
<style>
  h1 { font-family: var(--font-display); font-weight: var(--display-weight); letter-spacing: var(--display-spacing); }
  .big { background: var(--brand); color: var(--on-brand); }
</style>
<section class="scene brand-dark"> … </section>
<img src="brand/logo/mark-on-dark.svg" width="90" alt="Night Bus">
<span class="brand-signature" style="width:300px;height:50px;color:var(--brand)"></span>
```

`brand.css` sets names and fonts only. It moves nothing and styles no headline, so it cannot damage a layout.

The flows for infographics, cheat sheets, diagrams, slides and screenshots find `brand/` beside the page or in a folder above it and link it when they create a page. `carousel` and `thumbnail` take its colours and typefaces with `start`, if no other look is named; for them `bk.py make` must have written `brand.json`. `--brand DIR` names another folder, `--brand none` switches it off. A `make` never changes a page that exists: link the brand there by hand. To a skill or model outside image-studio say: "Follow `brand/DESIGN.md` and link `brand/brand.css`."

## Photos and thumbnails

The `photo` flow can place the logo on export. Elsewhere use the PNG files with a clear ground, and `brand.json` for values in scripts.

- Thumbnail: the signature colour covers a big area or the headline block, not a thin line. Logo off: the profile picture already sits beneath it.
- Photo: brand through crop, one colour and the signature detail. Do not tint skin in the brand colour.

## Films

`film-look.txt` holds typefaces and colours by role, light and dark. Copy one block into the settings of the storyboard, or give it to whatever makes the film, and bring the files of `brand/fonts` along.

## Two channels

`brand/` is the main one. For a second channel copy the folder's `DESIGN.md` to `brand/SECOND/`, change **one or two** things (the signature colour, or the detail), and run the commands with `--brand brand/SECOND`. If more has to change, it is a separate brand.

## Words for another model

Paste this when a tool cannot read files:

> Fixed: signature colour #…, used once and big; headlines in …; the logo as supplied. Flexible: … Free: picture, idea, layout. Do not repeat an earlier layout. Never …
