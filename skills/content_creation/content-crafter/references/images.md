# Image Prompts

Output: `image_prompts.md` in the draft folder. Load this file only when the user asked for images (SKILL.md step 10). Write the prompts from the finished post, not from the draft, so every image matches what is published.

Reviewed October 2026. Image models change fast; the rules below keep what holds across GPT Image, Gemini (Nano Banana), FLUX, and Stable Diffusion XL.

Contents: Image count · Brief · Tell a story · Job · Placement and format · Prompt template · Truth and safety · Avoid · Other models · File layout · Pre-save checklist

## Image count

Use the number the user gave. If they asked for images without a number, SKILL.md step 3 asks with these options (recommended first) plus "Other (tell me)". Never write more than 4. For X, the post count is not known when this is asked, so the answer is a ceiling: if the finished `x_posts.md` has fewer posts, write one image per post and report the shortfall in the final message.

| Target | Options |
|---|---|
| LinkedIn | 1 (recommended), 2, 3, None |
| X | 1 (recommended), 2, 3, None |
| Medium | 1 cover (recommended), cover + 1 inline, cover + 2 inline, None |

## Brief (do this before any prompt)

For each image, write down, from the post only:

1. The one claim the image carries, in 12 words or fewer. With several images, each carries a different section's idea, never a variant of the same idea.
2. The one feeling it should create: surprise, relief, tension, or curiosity, whichever the post's truth supports.
3. Three concepts: (a) a story moment (next section), (b) a visual metaphor built on one concrete everyday object, (c) a simple diagram of 4 elements or fewer. Pick the one that makes the claim clearest at phone size. A story moment or metaphor usually beats a diagram in a feed. When the post has no moment, use a plain literal scene for (a).

The brief is working material. Only the chosen concept goes in the file.

## Tell a story

A picture can't show a sequence, so it has to make the viewer supply the rest. Draw the instant just before or just after the turn, and leave one clue to what happened. The viewer asks "what happened here?", and the post answers.

- **Choose the instant from the post.** Before the turn gives dread (the hand about to press send). After it gives consequence (the empty chair).
- **One clue, one contradiction.** Something ordinary with one thing wrong beats a dramatic scene. Say in the prompt exactly what is wrong and where, because models tidy it away.
- **Let objects carry the feeling.** A pushed-back chair and a cold mug say more than a worried face, and they avoid the problem of drawing real people.
- **Light and space do the mood.** One lit object in a dim room is lonely; the same object in morning light is relief. Match the feeling in the brief.
- **Across several images,** bring back the same object changed: closed on the cover, open further down. Each image still carries its own claim.

| Mood only | Tells a story |
|---|---|
| A stressed engineer at a desk | An office at night, one screen lit, the chair pushed back at an angle, a full mug gone cold |
| A shield protecting data | A row of labelled archive boxes with green stickers; the nearest has its lid off, and it is empty |
| A happy team celebrating | A whiteboard wiped clean except for one circled word, marker still uncapped |

The scene is an illustration of the post's idea, so keep it drawn rather than photoreal when it could be taken for a record of the event. Skip this for explainers and charts, where a clear structure is the job.

## Job

- **Scroll-stopper** (default for LinkedIn and X, and for every Medium cover): one main subject, strong contrast with the background, generous empty space, little or no text. It must read as a thumbnail on a phone.
- **LinkedIn exception:** the strongest LinkedIn images are the artifact people save (a diagram, screenshot, chart, or cheat sheet). When the archetype's Image line in `references/linkedin-archetypes.md` flags a diagram, chart, or design tool (for example explainer, checklist, resource drop, contrarian with maths), use the Explainer job below and flag it for that tool; use Scroll-stopper for the other archetypes.
- **Explainer** (only when the post's point is a process, comparison, or number): give the exact structure in the prompt, for example "4 boxes left to right labelled exactly 'Draft', 'Edit', 'Verify', 'Publish', one arrow between each, nothing else". If it shows numbers or a chart, add a note under the prompt: "Build this in a chart or diagram tool; image models often get data and labels wrong." Image models get only about half of infographics fully correct.

## Placement and format

| Target | Placement | Aspect ratio |
|---|---|---|
| LinkedIn | Feed image | 4:5 portrait (1080×1350); 1:1 (1080×1080) if the user prefers square |
| X | Image attached to one post in `x_posts.md` | 16:9 (1600×900) |
| Medium cover | Top of the story, also used as the preview | 16:9 (1600×900) |
| Medium inline | After a named `##` subhead in the post | 16:9 or 3:2 |

Put the aspect ratio in the prompt itself, not only in the file's notes.

## Prompt template (GPT Image and Gemini)

Write plain, specific prose in this order. Fill every line; leave out "Text" only when the image has no text.

```
Use case: <placement> for a post about <topic>; must read clearly on a phone.
Scene: <setting, background, time of day>.
Subject: <one main subject and what it is doing>.
Details: <light direction, camera angle, materials and textures, colour palette>.
Style: <editorial photo | flat vector illustration | isometric 3D | paper-cut | ink sketch>.
Text (exact): "<WORDS>" in <font style>, <colour>, <position>. Render verbatim; no other text.
Constraints: no logos, no watermark, <what must stay empty or clean>.
Format: <aspect ratio>.
```

- Name concrete things ("soft window light from the left on a cracked ceramic mug"), never vague praise ("beautiful, professional, stunning").
- Skip legacy tokens: "8K", "masterpiece", "trending on ArtStation", "ultra-detailed".
- One style per prompt and no contradictions ("minimal but highly detailed").
- Prefer illustration styles. Use "editorial photo" only for objects or places, never for people or events.

## Truth and safety

- On-image text is at most 6 words, comes from the post's own wording, and adds something the post's first line does not. Any number in it must appear in the source draft. Otherwise use no text.
- Never a photoreal person, event, or screenshot that did not happen, and never a fake chart of results. Show the idea through a metaphor or an illustration instead.
- No real person's likeness, no brand logos, no trademarked products or characters.
- Do not tell the user to strip AI metadata or content-credential labels.

## Avoid

- AI and tech clichés: robots, glowing brains, handshakes, lightbulbs, chess pieces, rockets, blue holograms, blue-purple neon.
- The glossy "AI look": plastic skin, symmetrical sci-fi scenes.
- Busy scenes with many small elements, and long text on the image.

## Other models (only when the user names one)

Add a second block under the main prompt for that model:

- **FLUX:** one prose paragraph, subject first, then setting, style, light. It ignores negative prompts, so turn every constraint into a positive state ("the rest of the image is clean and free of lettering", not "no text"). Hex colour codes are allowed.
- **Stable Diffusion XL:** a short comma-separated keyword prompt (subject and style first, under 75 tokens) plus a separate `Negative:` line (for example: text, watermark, logo, cluttered, deformed, extra limbs, blurry). Leave text off the image and add the note "Add the text afterwards in a design tool."

## File layout

`image_prompts.md` holds only the prompts and their notes. With several platforms in one run, use one `## <Platform>` section per platform. For X, give each image to a different post and head it `## Image N: X post M`; prefer the posts whose note block in `x_posts.md` says an AI illustration would help (over the ones whose evidence is the author's own screenshot or chart), and build on the "Image" line of that note.

````markdown
# Image prompts: <post title or first words>

## Image 1: <placement>

- **Concept:** <one line: the claim and the chosen scene or metaphor>
- **Aspect ratio:** <ratio>

```
<prompt from the template>
```

- **Alt text:** <one sentence describing the image> (Medium only)
- **Caption:** <one short line from the post> (Medium inline only)
- **Check after generating:** spelling of any text, hands and faces, every label and number, legible when cropped to phone size.
````

## Pre-save checklist

- [ ] The number of images matches the user's answer (for X, capped at the number of posts), and no more than 4
- [ ] Each image carries a different claim from the finished post
- [ ] A story image shows one instant and one clue, and the post answers the question it raises
- [ ] Every prompt states placement, one subject, style, constraints, and aspect ratio
- [ ] On-image text is 6 words or fewer, from the post, with numbers only from the draft
- [ ] No photoreal people or events, no fake screenshots or result charts, no logos, no cliché from "Avoid"
- [ ] Charts or numbers carry the "build this in a chart or diagram tool" note
- [ ] FLUX or SDXL blocks appear only if the user named that model
