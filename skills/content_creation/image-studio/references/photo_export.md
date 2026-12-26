# Crop and export

Contents: [Formats](#formats) · [Crop](#crop) · [When it does not fit](#when-it-does-not-fit) · [Finish](#finish) · [Carousel](#carousel) · [Files](#files)

```bash
PY SKILL/scripts/photo/photo.py export RECIPE --for instagram,story,1200x1500 [--type jpg|png|webp|tif] [--quality 93]
```

## Formats

**A print:** give the size in centimetres, width first: `--for 15x10cm` (300 dots per inch; JPG is what photo labs take). A print shows less than a screen: deep shadows close up and very pale pictures look flat, so lift the shadows of a dark picture a little and say so.

`photo.py formats` prints all names with their sizes and what covers the picture there. For a feed, upright 4:5 takes the most room on a phone, so `instagram` or `linkedin` is the default. Platforms change their sizes: if something looks cropped in the app, give the size as `WIDTHxHEIGHT`.

## Crop

The crop is made from faces, else from the subject, else from the middle. It is only a guess, so open the `LOOK AT` picture that export prints. Change it under the name you export (`story`, `1200x1500`, `15x10cm`), or for all under `all`; what stands under the name wins:

```json
{"crop": {"all": {"center": [0.42, 0.5]}, "story": {"center": [0.4, 0.45], "zoom": 1.15}, "wide": {"box": [0.0, 0.2, 1.0, 0.75]}}}
```

What to look for: the subject off the centre line with room in front of it, or exactly centred if it is symmetrical. No half things at the edge. The horizon above or below the middle. If in doubt, crop tighter: a phone screen is small.

In `story`, keep faces and signs out of the top 14 % and the bottom 20 %. Small things that matter, such as birds or a boat, get lost there too. In `avatar`, keep the head inside the circle.

## When it does not fit

A wide group in an upright format loses people. `{"fit": "pad", "color": "#f4f1ea"}` shows it whole on a coloured area; take the colour from the photo. Black or white always work. A small file enlarged a lot gives a `CHECK`: zoom out, or use a smaller format.

## Finish

Applied after the crop, so that each format gets its own: `vignette` 8-18 if you should not notice it; `vignette_center` on the subject; `grain` 10-20 for film, 0 for products; `border` 3-5 % for a gallery look; `sharpen` 35 is right for screens, 20 for soft portraits.

## Carousel

One recipe style for all, the same format, and the strongest first. For a panorama over several slides, export it at `WIDTHx1350` with a width of 1080 times the number of slides, then cut it with a few lines of your own Python using `PY`.

## Files

They lie next to the recipe as `PHOTO_FORMAT.jpg`, or `PHOTO_RECIPE_FORMAT.jpg` when the recipe has a name of its own, in sRGB, without the camera's data or place. A new export with the same recipe name replaces the older export. Instagram compresses again, so sharp JPEGs of exactly the right size do best; PNG brings nothing for photos. `full` with `--type tif` only for a print shop that asks for it.
