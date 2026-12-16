# Image prompts: Our incremental load silently skipped orders

## Image 1: LinkedIn feed image (explainer diagram)

- **Concept:** A 48-hour overlap window re-reads rows that the updated_at watermark would otherwise miss.
- **Aspect ratio:** 4:5 portrait (1080×1350)

```
Use case: LinkedIn feed image for a post about incremental data loads; must read clearly on a phone.
Scene: Plain off-white background, no decoration.
Subject: A horizontal timeline with three boxes left to right, labelled exactly 'Watermark', '48-hour overlap window', 'Every run', one arrow between each, nothing else.
Details: Flat, even lighting; dark grey lines; the overlap box drawn in a slightly darker tone than the others.
Style: Flat vector diagram.
Text (exact): "Watermark", "48-hour overlap window", "Every run" in a clean sans-serif, dark grey, in a row across the middle. Render verbatim; no other text.
Constraints: no logos, no watermark, the rest of the image is clean and free of lettering.
Format: 4:5 portrait, 1080x1350.
```

Build this in a chart or diagram tool; image models often get labels and layout wrong.

- **Check after generating:** spelling of every label, the three boxes and two arrows, legible when cropped to phone size.

## Image 2: LinkedIn feed image (scroll-stopper)

- **Concept:** Most of the nightly work was redoing work that was already finished.
- **Aspect ratio:** 4:5 portrait (1080×1350)

```
Use case: LinkedIn feed image for a post about not rebuilding data every night; must read clearly on a phone.
Scene: Plain pale grey kitchen counter, soft daylight from the left, empty background above.
Subject: One white ceramic plate, already clean, held under a running tap.
Details: Soft window light from the left, shallow depth of field, a few water droplets on the plate, neutral palette of white, grey and one muted blue for the water.
Style: Flat vector illustration.
Constraints: no logos, no watermark, no text, the rest of the image is clean and free of lettering.
Format: 4:5 portrait, 1080x1350.
```

- **Check after generating:** the plate is the only subject, the water and plate are clear at phone size, no stray objects.
