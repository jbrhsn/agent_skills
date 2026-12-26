# image-studio

<p align="center">
  <img src="../../../assets/readme/hero-image-studio.svg" alt="Every picture, in one look: twelve flows for still pictures" width="100%">
</p>

Makes, edits and checks still pictures on your own computer: logos, thumbnails, carousels, infographics, diagrams, photos and more. Every picture-making capability in this repo lives here, and every flow also works alone.

The skill's stance: the agent brings the idea and the taste, scripts do the placing, measuring and checking, and you decide. It never invents numbers, quotes or results, never changes your original files, and never removes working files before you said yes to the result.

## How it works

<p align="center">
  <img src="../../../assets/readme/diagram-image-studio.svg" alt="Choose the flow, make the picture, check it, approve it" width="100%">
</p>

`SKILL.md` only finds the flow you need. The agent then reads that flow's guide, so a favicon does not cost the reading of a carousel. Ask for one picture and you get one picture.

| Flow | You get |
|---|---|
| brand | a `brand/` folder: colours, typefaces, logo versions and one returning detail; also a check whether a piece is on brand |
| logo | eight concepts, three variants of your choice, then SVG, PDF, PNG, app icon and favicon |
| thumbnail | three YouTube thumbnails or Short covers with different ideas to choose from |
| carousel | slides for LinkedIn (PDF) and Instagram (pictures), with the post text |
| infographic | one picture that proves one message, from facts or data |
| cheatsheet | 1 to 4 pages to look things up in, as PDF and pictures |
| diagram | a flowchart, architecture, process or cutaway, checked against a list of facts |
| slides | one offline page to click through while you record or talk |
| photo | a photo corrected, graded, cropped, cut out and exported for each platform |
| screenshot | a real screen, code, output or table made clear, with private details covered |
| drawing | scenery, a backdrop, a desk scene or a single object, also with a see-through ground |
| prompt | `image_prompts.md`: prompts for an AI image generator, for scenes the other flows cannot draw |

The pictures lie in a subfolder of your project named after the product. In a new conversation, ask where your project stands; the agent asks the skill and goes on there. A `brand/` folder in the project is found and used by the other flows.

## With other skills

It needs no other skill. If something else is being made, such as a film that needs a backdrop or a post that needs a cover, the agent can use this skill on the way: it takes size, colours and style from that work and puts the file where it is needed.

## External dependencies

You need Python 3.9 or newer. Everything else is downloaded once, after telling you the size, into the root of the repo you work in, never into the skill's folder or a global install:

| Folder | Holds | Comes from |
|---|---|---|
| `assets/tools/` | `uv`, Python 3.12, Python packages, `ffmpeg`, download cache | PyPI, GitHub |
| `assets/tools/chrome/` | headless Chrome | Google's Chrome for Testing |
| `assets/tools/fonts/`, `assets/tools/fontsource/` | typefaces | Google Fonts on GitHub, npm |
| `assets/tools/photo-studio/`, `assets/tools/screenshot-code-studio/` | separate Python packages for these two flows | PyPI |
| `assets/models/` | ISNet and BEN2 (cut-outs), YuNet (faces), Whisper base (speech in a video) | GitHub, Hugging Face |

**How it works.** The agent runs a check that changes nothing, tells you what is missing and how big it is, then installs only what the flow needs. Later runs find it there. A `uv`, Chrome, Edge, Chromium or Brave you already have may be used instead of a download.

**Git.** Setup writes a `.gitignore` into each of these folders, so nothing in them is committed. Your repo's own `.gitignore` is not changed.

**Removing it.** Delete `assets/tools/` and `assets/models/`; the next setup fetches them again. Other skills in the repo may share them.

| Flow | Download |
|---|---|
| prompt | none |
| brand, infographic, cheatsheet, diagram, slides, drawing | none if Chrome, Edge, Chromium or Brave is installed; else a headless Chrome, 100 MB |
| logo | up to 90 MB, plus typefaces |
| carousel | up to 70 MB, plus Chrome |
| photo | up to 100 MB; 179 MB more to treat the subject apart from its background |
| screenshot | about 150 MB, plus Chrome |
| thumbnail | about 110 MB, plus Chrome; up to 1.5 GB of tools and 0.7 GB of models more to cut out people or read a finished video |

The photo and screenshot flows need Python 3.12 or `uv` for their installation; `uv` fetches the right Python by itself.

## What to know before you use it

- **Internet:** setup, the search for free photos, the study of thumbnails on YouTube, and a website you ask it to measure for a brand. Your pictures are not uploaded.
- **It does not draw people.** It uses your photos, or the prompt flow describes a scene for an image generator you use yourself.
- **Logos:** nobody checks them against registered trade marks; do that before business use.
- **Private details in screenshots:** mails, phone numbers, cards and keys are found by the program. Names, faces and addresses are not, so look once before you post.
- **Models:** a small model can carry out every flow. Ideas and drawings get better with a stronger one, and a model that cannot see pictures should say so.

## Files

| Path | Purpose |
|---|---|
| `SKILL.md` | Finds the flow; the rules for all flows |
| `flows/` | One guide for each flow, with its commands and stops |
| `references/` | Craft and formats, each named after its flow and read at the step that needs it |
| `scripts/` | Programs the guides call; `studio.py` does the setup and says where work stands |
| `assets/` | Finished examples that show the level, starting pages, icons and typefaces |

`argument-hint` in the frontmatter is a Claude Code extension: it shows that the skill takes a flow and a file. Other platforms ignore it.

**Licences of what is bundled:** Phosphor icons under MIT (`assets/shared/icons/LICENSE-phosphor.txt`), typefaces under the SIL Open Font License (`assets/shared/fonts/LICENSE-*`), the face finder YuNet under MIT (`assets/photo/models/`), Dagre under MIT (`scripts/diagram/LICENSE-dagre.txt`).

## Example requests

> Design a logo for my bakery, then a brand folder with it.

> Make a LinkedIn and Instagram carousel from this article.

> Three thumbnails for `videos/backup/`.

> Show in this screenshot where to turn off autosave, and hide my email address.

> Draw how a payment travels from the phone to the bank.

> I need a wooden desk by a window in the evening, 1920x1080, as a backdrop.

> Write an image prompt for the cover of `medium_article.md`.

> Turn `draft.md` into an infographic, a carousel and a thumbnail in one look.
