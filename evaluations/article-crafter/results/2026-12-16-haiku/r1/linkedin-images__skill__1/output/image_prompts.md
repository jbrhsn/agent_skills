# Image prompts: Our incremental load silently skipped some orders

## Image 1: Feed image, diagram

- **Concept:** Only rows changed since the last successful run get processed, and a 48-hour overlap window re-reads recent rows so late edits are caught.
- **Aspect ratio:** 4:5 portrait (1080×1350)

```
Use case: LinkedIn feed image for a post about switching a nightly data job to incremental loads; must read clearly on a phone.
Scene: Plain off-white background, no decoration.
Subject: A horizontal timeline with three marked points labelled exactly "Last run", "48-hour overlap", and "Today", with a shaded band covering the overlap and one row of small dots inside the band showing changed rows.
Details: Flat, even lighting; dark slate lines and labels on the off-white background; one accent colour (teal) for the overlap band only.
Style: Clean flat diagram, no shadows or gradients.
Text (exact): "Last run", "48-hour overlap", "Today" in a bold sans-serif, dark slate, placed under their marks. Render verbatim; no other text.
Constraints: no logos, no watermark, the rest of the image is clean and free of lettering.
Format: 4:5 portrait, 1080×1350.
```

Build this in a chart or diagram tool; image models often get labels and layout wrong.

## Image 2: Feed image, scroll-stopper

- **Concept:** The nightly job finished at 7:40 a.m., twenty minutes before the dashboards opened.
- **Aspect ratio:** 4:5 portrait (1080×1350)

```
Use case: LinkedIn feed image for a post about a nightly data job that ran too late; must read clearly on a phone.
Scene: An empty office corridor at dawn with pale early light from a window on the left.
Subject: A large wall clock at the centre-left showing 7:40, and a closed office door on the right with a small sign that reads exactly "Dashboards".
Details: Soft light from the left, long muted shadows on the floor, warm grey and cream palette with one muted red accent on the clock's second hand.
Style: Flat vector illustration with simple shapes, no photorealism.
Text (exact): "Finished 7:40 a.m." in a bold sans-serif, dark grey, across the top third. Render verbatim; no other text.
Constraints: no logos, no watermark, no people, the rest of the image is clean and uncluttered.
Format: 4:5 portrait, 1080×1350.
```
