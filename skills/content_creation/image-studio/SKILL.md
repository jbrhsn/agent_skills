---
name: image-studio
description: Makes, edits and checks still pictures locally, and writes prompts for AI image generators. Use when the user wants a logo, favicon or app icon; a thumbnail or cover; a LinkedIn or Instagram carousel; an infographic or data poster; a cheat sheet or quick reference; a diagram, flowchart or architecture picture; interactive slides to record a lesson from; a picture or image prompt for a post; a photo retouched, graded, cropped or cut out; a screenshot, code snippet, terminal output or table marked up or with private details hidden; a drawn backdrop, scene or object, also for a film; or a brand kit with colours, fonts and logo versions. Also use to check whether a picture is on brand, to turn an article, script or data into pictures, or to make several of these in one look. Not for films, video editing, voice or sound, PowerPoint files, taking screenshots, app or website interfaces, or text-only posts.
argument-hint: "[flow] [file or folder]"
---

# Image studio

Twelve flows in one skill. Each works alone, and together they give one subject one look. You decide meaning and taste; the scripts place, measure and check. Everything runs on the user's computer.

**This page only finds the flow. Read the flow's guide before you run anything:** its steps, commands and stops stand there, not here. Read only the guides of the flows you use, each when its step begins.

## 1. Find the flow

| The user wants | Flow | Guide |
|---|---|---|
| colours, fonts, logo versions and a look that returns in every piece; a check whether something is on brand | brand | `flows/brand.md` |
| a logo, symbol, wordmark, favicon or app icon; an old logo judged, redrawn or vectorised | logo | `flows/logo.md` |
| a YouTube thumbnail or the cover of a Short | thumbnail | `flows/thumbnail.md` |
| a post people swipe through, for LinkedIn, Instagram or both | carousel | `flows/carousel.md` |
| one picture that proves one message; data, a comparison or a timeline as a poster | infographic | `flows/infographic.md` |
| a sheet to look many things up in, 1 to 4 pages | cheatsheet | `flows/cheatsheet.md` |
| how something works, connects or happens: flowchart, decision tree, architecture, process, labelled parts | diagram | `flows/diagram.md` |
| an interactive page to click through while recording or talking | slides | `flows/slides.md` |
| a real photo fixed, retouched, graded, cropped, cut out or prepared for posting | photo | `flows/photo.md` |
| a real screenshot, code, a code change, terminal output or a table (also from a CSV) made clear; private details covered | screenshot | `flows/screenshot.md` |
| scenery, a backdrop, a desk scene or a single object that does not exist as a photo | drawing | `flows/drawing.md` |
| a prompt for an AI image generator; a scene with people, or a painted or photographic illustration for a post or article | prompt | `flows/prompt.md` |

- **Called with a flow's name** ("logo Night Bus"): go to that guide at once.
- **One thing asked for, one thing done.** Name what could come next in one sentence and do not start it: "a mug for my thumbnail" is a mug, not a thumbnail.
- **Two flows fit?** One message is `infographic`, many answers to look up are `cheatsheet`, arrows between things are `diagram`. Pages to swipe are `carousel`, pages to click while speaking are `slides`. The user names a code file, an output, a table or a screenshot: `screenshot`, also when the picture explains why that code behaves as it does; the real lines are shown. A new mark that needs an idea is `logo`; versions of an existing one with colours and fonts are `brand`. "An image for my post", with no kind named: read the post, then take the flow that proves its point (a process is `diagram`, numbers are `infographic`, the real result is `screenshot`), and `prompt` only when a scene says it best. Ask only if it stays unclear, with one question.
- **Not here:** people drawn from nothing (`prompt` can describe them for an image generator), films, sound, PowerPoint, text-only posts. If the user wants one of these, check whether an available skill does it and use that; if none does, say in one line that it is not done here.

### Several flows together

| Wanted | Order |
|---|---|
| everything in one look | `brand` first, to its end; then every other flow finds `brand/` by itself |
| a new channel or business | `logo`, `brand` with that logo, then the pieces |
| one article or script as several posts | `brand` if they have none and want one; then `infographic`, `carousel`, `thumbnail`, one after the other, each with its own idea and not the same picture three times |
| a thumbnail with the user's photo | `thumbnail`; it cuts the photo out itself. `photo` before it only if the photo is dark, tinted or crooked |
| a drawn backdrop or object in another piece | `drawing` with `place: cutout` for an object; then use its PNG as a picture in the other flow |
| a diagram inside slides | `diagram`, then its `scene` command writes a scene for the `slides` page |
| a screenshot or code inside a carousel or slides | `screenshot`, then use its PNG as a picture there |

Give one flow's final file to the next, never something from `_work/`. Tell the user the order before you begin; finish one piece, with its yes, before the next.

### As part of other work

A film may need a backdrop, a post a cover, a chapter a diagram. Then the picture serves that work:

- Take size, colours, typefaces and drawing style from it, not from the flow's defaults. Something laid over other pictures needs a see-through ground.
- Put the final file where that work expects it, under the name it uses, and hand over the credit line if there is one.
- One yes is enough: the user may approve the picture where they see it in use. Clean up after that yes.
- Then go back to the work that asked. Do not offer further pictures.

## 2. Begin, or go on

In every command, `SKILL` is the full path of this folder. `flows/...`, `references/...` and `assets/<flow>/...` in the guides are seen from this folder too. Run commands from the root of the user's repo; tools go to `assets/tools/`, models to `assets/models/`, once for all flows.

```bash
python3 SKILL/scripts/studio.py setup --for carousel infographic     # what is missing for these flows, with its size; changes nothing
python3 SKILL/scripts/studio.py next PROJECT                         # work begun before: how far each piece is, what comes next, which guide
```

If something is missing, tell the user the size, then add `--install`. On Windows use `python` for `python3`.

**Where downloads go.** Setup puts every tool, package, font and model into `assets/tools/` or `assets/models/` of the user's repo and gives each folder a `.gitignore` that keeps it out of Git. Let setup do it: do not install with `brew`, a global `pip` or `npm`, or into this skill's folder, because the user should be able to see, share and delete everything in one place. Never commit these folders, and do not remove their `.gitignore` files.

**After a new conversation, or a long one that was summarized: run `next`, then read the guide it names again,** even if you know it from before. Do not explore the folder instead.

Each piece has its own subfolder in the project, named after its product (`logo/`, `carousel/`, `infographic/`), and `brand/` lies beside them. Everything on the way is in `_work/`.

## 3. Rules for every flow

- **The stops belong to the user.** Where a guide says stop or wait, show what it names and wait for their answer. Silence or your own judgement is no yes. Skip a stop only if they ask you to skip that one.
- **Clean up only after their yes** to the final result, with the command the guide names, never by hand.
- **The user's own file is the source.** Find it in their project and read it first. Files in `assets/` of this skill are examples of the level, never a source, even if one has the same name. Not found: ask.
- **Only real things:** no invented numbers, names, quotes, results or experiences. Check what disagrees with your knowledge, also in the user's text, and tell them.
- **The user's originals are never changed.** People in photos stay themselves. Logos of others are not redrawn.
- **Brand:** if `brand/` is there, the flows use it by themselves and say so. Read `brand/DESIGN.md`: keep what it calls fixed. The idea, picture and layout stay free. `--brand none` switches it off. An unfinished kit (no logo yet) is good enough for a piece; do not finish it unasked.
- **No default look.** Take colour and type from the subject. Undecided work becomes navy with one bright accent, or cream with terracotta.
- **`FIX` lines and errors** must go. **`CHECK` lines and notes** are solved, or you have a reason and tell the user.
- **Look at the picture yourself** before you show it. A clean report does not see an ugly drawing or a wrong idea.
- **Keep it cheap.** Do not read scripts, logs, `.json` files or finished HTML pages; the commands print what matters. Look at the collage they name, not at single files.
- **Free material** only under public domain, CC0 or CC BY, with its credit.
