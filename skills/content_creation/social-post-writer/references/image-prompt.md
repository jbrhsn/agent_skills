# Image Prompts (tool-agnostic)

Turn an approved visual concept into a prompt that works in any modern image generator. Fill-in template: [image-prompt-template](../assets/image-prompt-template.md).

## Principles

1. **Order matters.** Most generators weight the start of the prompt more. Purpose and subject go first.
2. **Full sentences** over keyword lists. Modern models follow descriptive sentences better.
3. **One subject.** Multiple competing subjects confuse the model and the reader.
4. **Design for the phone.** The main element must read in one second at small size.
5. **Reserve text space.** If text will be overlaid later, say where the empty area is.

## The seven parts (in order)

| Part | What to specify | Example |
|---|---|---|
| Purpose | Platform, format, the claim it supports, the hook it pairs with | "A LinkedIn portrait image supporting the claim that posting daily stalls growth." |
| Subject | One specific subject, doing something | "A tired content creator surrounded by a tall stack of identical paper posts." |
| Composition | Aspect ratio and size from profile §7, subject position, empty space for text | "4:5 vertical. Subject in the lower two-thirds. Top third plain for a headline." |
| Style | One medium + one mood word | "Bold flat vector illustration, slightly humorous." |
| Lighting & colour | Lighting + 2–3 named colours/hex | "Soft even lighting. Palette: deep navy, warm coral, off-white." |
| Text | Exact string, font style, placement, or "no text" | "Exactly 'POST LESS' in bold sans-serif, centred at the top." |
| Constraints | What must not appear | "No logos, no watermark, no extra text, no stock clichés, no real people." |

## Text in images

- Keep in-image text to **≤6 words**, in quotes, with font style and placement.
- Text rendering fails more on long strings and small fonts. For anything longer, generate with "no text" and add text in a design tool.
- Spell-check generated text every time.

## Style options that stand out from the feed

Flat vector illustration · bold editorial caricature · hand-drawn whiteboard sketch · paper cut-out collage · isometric 3D · risograph print · minimal line art · bold typographic poster · candid documentary photo (only for non-real-event scenes).

Pick one style per user and reuse it across posts for recognition.

## Default constraints (always include)

No logos, no brand marks, no watermark, no signature, no extra text, no real or identifiable people, no copyrighted characters, no stock clichés (handshakes, lightbulbs, people pointing at screens, glowing brains).

## Iterate

1. Generate 3–4 variations.
2. Change **one variable** per round (composition → style → colour → text). Don't rewrite the whole prompt.
3. Check at phone size.
4. Record the final prompt and style in the output so the user can reuse it.

Ratios by platform (details in profile §7): LinkedIn 4:5 (1080×1350), X 16:9 (1200×675), Medium cover ~16:9 (1200×680, subject centred because Medium crops it).

## Carousel and multi-image prompts

For LinkedIn carousels, X thread images and Medium inline image sets, write one **style block** (style, palette, lighting, constraints) and reuse it verbatim in every slide's prompt so slides stay consistent. Vary only subject and text per slide.

## Tool notes (optional)

The template works as plain text everywhere. If the user names a tool, adapt only syntax: some tools take aspect ratio as a parameter instead of words, some accept a separate negative prompt field (move the Constraints part there).
