# Prompts for an image generator

The outcome: `image_prompts.md`, holding prompts the user can paste into their image generator and get a usable picture on the first or second try. This flow writes text only. It needs no setup and generates nothing itself.

Reviewed October 2026. Image models change fast; the rules below keep what holds across GPT Image, Gemini (Nano Banana), FLUX, and Stable Diffusion XL.

Contents: Is a prompt the right answer? · Count · Brief · Tell a story · Job · Placement and format · Prompt template · Truth and safety · Avoid · Other models · File layout · Check, then deliver

## Is a prompt the right answer?

A generator is good at scenes, moods, people and painted surfaces. It is bad at exact things: only about half of generated infographics are fully correct. So send exact work to the flow that measures it, and say so in one line:

| The picture must show | Take |
|---|---|
| numbers, a comparison, a timeline | `infographic` |
| a process, parts, how things connect | `diagram` |
| a real screen, code, output, table | `screenshot` |
| scenery or an object without people | `drawing` gives it now; a prompt gives a painted or photographic version |
| a scene with people, a metaphor, an illustration style | a prompt |

If the user asked for a prompt by name, write the prompt, and mention the better flow only if the picture needs exact labels or numbers.

## Count

Use the number the user gave. Without one, write 1: a single strong picture is what most posts carry. Offer more in one sentence: up to 3 in all for a feed post, or a cover with 1 or 2 inline pictures for an article. More than 4 needs a reason from the text.

## Brief (before any prompt)

Work from the finished text (post, article, script), not from its draft, so every picture matches what is published. For each picture write down, from that text only:

1. The one claim the picture carries, in 12 words or fewer. With several pictures, each carries a different section's idea, never a variant of the same one.
2. The one feeling it should create: surprise, relief, tension, or curiosity, whichever the truth of the text supports.
3. Three concepts: (a) a story moment (next section), (b) a visual metaphor built on one concrete everyday object, (c) a simple structure of 4 elements or fewer. Pick the one that makes the claim clearest at phone size. A story moment or metaphor usually beats a structure in a feed. When the text has no moment, use a plain literal scene for (a).

The brief is working material. Only the chosen concept goes in the file.

## Tell a story

A picture can't show a sequence, so it has to make the viewer supply the rest. Draw the instant just before or just after the turn, and leave one clue to what happened. The viewer asks "what happened here?", and the text answers.

- **Choose the instant from the text.** Before the turn gives dread (the hand about to press send). After it gives consequence (the empty chair).
- **One clue, one contradiction.** Something ordinary with one thing wrong beats a dramatic scene. Say in the prompt exactly what is wrong and where, because models tidy it away.
- **Let objects carry the feeling.** A pushed-back chair and a cold mug say more than a worried face, and they avoid the problem of drawing real people.
- **Light and space do the mood.** One lit object in a dim room is lonely; the same object in morning light is relief. Match the feeling in the brief.
- **Across several pictures,** bring back the same object changed: closed on the cover, open further down. Each picture still carries its own claim.

| Mood only | Tells a story |
|---|---|
| A stressed engineer at a desk | An office at night, one screen lit, the chair pushed back at an angle, a full mug gone cold |
| A shield protecting data | A row of labelled archive boxes with green stickers; the nearest has its lid off, and it is empty |
| A happy team celebrating | A whiteboard wiped clean except for one circled word, marker still uncapped |

The scene illustrates the idea of the text, so keep it drawn rather than photoreal when it could be taken for a record of the event. Skip this section where a clear structure is the job.

## Job

- **Scroll-stopper** (default for feeds and for every article cover): one main subject, strong contrast with the background, generous empty space, little or no text. It must read as a small picture on a phone.
- **Explainer** (only when the user wants a generated one although a flow here would be exact): give the exact structure in the prompt, for example "4 boxes left to right labelled exactly 'Draft', 'Edit', 'Verify', 'Publish', one arrow between each, nothing else". Under the prompt add: "Check every label and number; image models often get them wrong."

## Placement and format

| Placement | Aspect ratio |
|---|---|
| LinkedIn or Instagram feed | 4:5 portrait (1080×1350); 1:1 (1080×1080) if the user prefers square |
| X, attached to a post | 16:9 (1600×900) |
| Article cover, also its preview | 16:9 (1600×900) |
| Inside an article, after a named subhead | 16:9 or 3:2 |
| Behind other things (slides, a film, a thumbnail) | the size of that piece, with the empty side named |

Put the aspect ratio in the prompt itself, not only in the file's notes. If the project has a `brand/` folder, name its signature colour and its look in the prompt; colours by hex value where the model follows them.

## Prompt template (GPT Image and Gemini)

Write plain, specific prose in this order. Fill every line; leave out "Text" only when the picture has no text.

```
Use case: <placement> for a piece about <topic>; must read clearly on a phone.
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

- Text in the picture is at most 6 words, comes from the source's own wording, and adds something its first line does not. Any number in it must stand in the source. Otherwise use no text.
- Never a photoreal person, event, or screenshot that did not happen, and never a fake chart of results. Show the idea through a metaphor or an illustration instead.
- No real person's likeness, no brand logos, no trademarked products or characters.
- Do not tell the user to strip AI metadata or content-credential labels. If the place of publication asks for AI pictures to be named as such, say so.

## Avoid

- AI and tech clichés: robots, glowing brains, handshakes, lightbulbs, chess pieces, rockets, blue holograms, blue-purple neon.
- The glossy "AI look": plastic skin, symmetrical sci-fi scenes.
- Busy scenes with many small elements, and long text in the picture.

## Other models (only when the user names one)

Add a second block under the main prompt for that model:

- **FLUX:** one prose paragraph, subject first, then setting, style, light. It ignores negative prompts, so turn every constraint into a positive state ("the rest of the image is clean and free of lettering", not "no text"). Hex colour codes are allowed.
- **Stable Diffusion XL:** a short comma-separated keyword prompt (subject and style first, under 75 tokens) plus a separate `Negative:` line (for example: text, watermark, logo, cluttered, deformed, extra limbs, blurry). Leave text out of the picture and add the note "Add the text afterwards."

## File layout

Save `image_prompts.md` beside the text it belongs to, or in the project folder if there is none. A file of that name is never written over: save `image_prompts_v2.md`. It holds only the prompts and their notes. With several places in one run, use one `## <Place>` section each, and name the exact post or subhead a picture belongs to.

````markdown
# Image prompts: <title or first words>

## Image 1: <placement>

- **Concept:** <one line: the claim and the chosen scene or metaphor>
- **Aspect ratio:** <ratio>

```
<prompt from the template>
```

- **Alt text:** <one sentence describing the picture> (articles)
- **Caption:** <one short line from the text> (inside an article)
- **Check after generating:** spelling of any text, hands and faces, every label and number, legible at phone size.
````

## Check, then deliver

- Each picture carries a different claim from the finished text.
- A story picture shows one instant and one clue, and the text answers the question it raises.
- Every prompt states placement, one subject, style, constraints, and aspect ratio.
- Text in the picture is 6 words or fewer, from the source, with numbers only from the source.
- No photoreal people or events, no fake screenshots or result charts, no logos, no cliché from "Avoid".
- FLUX or SDXL blocks appear only if the user named that model.

Give the path and each concept in one line. If an available tool or skill can generate pictures, offer to run the prompt there; generate only after the user's yes, because it may cost money and sends the prompt to a service. A generated picture that comes back can go on in the `photo` flow (crop, cut out) or as a picture in another flow.
