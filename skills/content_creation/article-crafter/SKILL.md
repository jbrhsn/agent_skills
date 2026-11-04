---
name: article-crafter
description: Turn a source draft (draft.md by default) into a platform-native LinkedIn post, Medium article, or a set of 2-5 X posts in the author's voice, plus optional AI image prompts for them. Use when asked to write, rewrite, or adapt a draft for LinkedIn, Medium, or X, or to write image prompts for such a post.
---

# Article Crafter

Turns a source draft into `linkedin_post.md`, `medium_post.md`, or `x_posts.md` (2-5 distinct posts by default, each with posting notes) in the draft folder, written in the voice defined by the project's `voice.md`. When the request mentions images, it also writes `image_prompts.md` there: prompts for generating the post's images with an AI image model.

**Out of scope:** other platforms (Substack, newsletters, blogs, Threads, Bluesky) and proofreading. For another platform, tell the user this skill supports only LinkedIn, Medium, and X, and continue with ordinary writing help if they still want it. For proofreading, edit normally without this skill.

## File locations

- **Project root** means the root of the current Git repository, or the current working directory if it is not inside one.
- **Draft folder** means the directory that contains the source draft, however deep it is. Example: for `posts/2026/launch/draft.md`, the draft folder is `posts/2026/launch/`.
- Every file this skill writes goes in the draft folder: the output file, its `_v2`/`_v3` copies, `image_prompts.md`, and `notes.md`. Never write them to the project root or the current directory unless that is the draft folder.
- `voice.md` is the only exception: always read or create it at `<project root>/voice.md`. Never look for it in, or copy it into, the draft folder.

## Inputs

- Source draft (required, never modify it): the file the user names; otherwise `draft.md` in the project root.
- `voice.md` in the project root (required). The template lives at `assets/voice.template.md` in this skill; never read the template as the author's voice.
- Target platform: LinkedIn, Medium, or X (required).
- Audience and goal: who the piece is for (a role in a situation) and what that reader should think, do, or save afterwards. Take them from the request, else from the draft; step 4 asks for whichever is missing.
- Optional: length, constraints.
- Optional: images. Only when the request mentions images, pictures, visuals, a cover, or image prompts: the number of images (step 3 asks if missing) and an image model name (FLUX or Stable Diffusion get an extra prompt version).

## Output mapping

| Target   | File               | Reference to load        |
|----------|--------------------|--------------------------|
| LinkedIn | `linkedin_post.md` | `references/linkedin.md` |
| Medium   | `medium_post.md`   | `references/medium.md`   |
| X        | `x_posts.md`       | `references/x.md`        |

Image prompts, when requested, go in `image_prompts.md` (reference: `references/images.md`).

If a file this skill writes (an output file, `image_prompts.md`, or `notes.md`) already exists in the draft folder, do not overwrite it. Save as `<name>_v2.md` (then `_v3`, and so on) and say so. Example: `x_posts_v2.md`.

## Workflow

If a branch below is unclear, read `references/examples.md` for six worked runs.

Steps 1-5 can each require a question. Collect every question from steps 1-5 and ask them in one message, then wait. Steps 4 and 5 need a draft that has been read; skip them if step 1 found none. If you cannot ask interactively (non-interactive run), list the step 1-3 questions in your final message and write the step 4-5 questions to `notes.md` in the draft folder, then stop.

1. **Source draft.** Use the file the user named, else `draft.md` in the project root. If neither exists, ask the user which file to use as the source draft, or to write an initial draft first. Done when the source draft is read in full.
2. **Voice.** Read `voice.md` in the project root.
   - Missing: copy `assets/voice.template.md` to `<project root>/voice.md`, tell the user you created it, and ask them to fill it in.
   - Title still contains `TEMPLATE`: the template is unfilled. Ask the user to fill it in and remove `TEMPLATE` from the title.
   - Done when a filled `voice.md` is read in full.
3. **Platform and images.** If the user did not name LinkedIn, Medium, or X, ask. If the request mentions images but gives no number, ask how many, offering the options for that platform from the "Image count" table in `references/images.md` (read only that table now). If the request does not mention images, ask nothing about them. In a non-interactive run, use the recommended count and say so in the final message. Done when the target, and the image count if images were mentioned, are known.
4. **Audience and goal.** Check the request and the draft for each of these:
   - Audience is known when either names a specific reader group: a role, a type of team, or a situation (for example "data teams weighing a cluster upgrade"). "Everyone", "professionals", and "other people" do not count.
   - Goal is known when either states what the reader should think, do, or save afterwards, or the draft closes with explicit advice addressed to a named reader.
   - For each one that is not known, ask with options: your top 3 suggestions, most fitting first and marked "(recommended)", plus "Other (tell me)". Build every suggestion only from what the draft says; never invent a persona or an outcome.
   - Done when audience and goal are known. Treat the answers as direction for the piece, not as new facts about the author.
5. **Gap check.** Read `references/core-principles.md` and apply its "Gap check" section to the source draft. If the draft is thin, ask the user up to 5 short, specific questions. Do not invent anything. Done when the draft passes, or when the user has answered (treat answers as source material alongside the draft).
6. Load ONLY the target platform's reference file. Do not read the other two.
7. Write the piece using `core-principles.md`, the platform file, `voice.md`, and the audience and goal. Start from the draft's own sentences and rewrite only what fails a named rule (core-principles section 9). For X, `references/x.md` sets the post count (by default 2-5, one per distinct angle in the draft) and the note block under each post; where it is stricter than core-principles on hook length, follow it.
8. Read `references/quality-control.md` and run the checks. Fix failures. Maximum 2 revision passes. If it still fails, deliver anyway and list the failures in your final message. For X, run the checks on every post.
9. Write the output file in the draft folder. Done when the file exists at `<draft folder>/<output name>`.
10. **Images (only if requested with a count of 1 or more).** Read `references/images.md` in full. Write the prompts from the finished post, run that file's pre-save checklist, fix failures (maximum 2 passes), and write `image_prompts.md` in the draft folder. Done when the file holds exactly the requested number of prompts, or for X one per post if `x_posts.md` has fewer posts than that.

## Rules

- Never invent statistics, quotes, results, names, or personal experiences. Example content in the voice template is not the author's; never use it.
- Preserve the author's claims and voice. Improve delivery, not meaning.
- If the user asks to make the piece "undetectable", "human-sounding", or able to pass an AI detector, apply core-principles section 9 and nothing more: no evasion tricks. Tell them no method guarantees a detector pass, and that their own wording and version history are the reliable defence.
- The output file contains publishable text only: no scores, notes, or commentary. The one exception is `x_posts.md`: each post sits in its own code block, and the note block `references/x.md` defines (job, evidence to attach, image, warm-up search) sits outside the code block. Notes never contain facts the draft does not support.
- Gaps, caveats, and unsupported claims go in your final chat message, not the file.
- Write only the requested platform unless the user asks for several.
- If several are requested, finish and quality-check each one independently.

## Final message (keep it short)

- Output path, relative to the project root
- Unsupported claims or factual gaps, if any
- A mismatch between the draft's topic and the expertise in `voice.md`, if any
- Quality checks that failed after revision, if any
- Up to 3 paragraphs that are mostly new wording, if any (first few words each), for the author to put in their own words
- LinkedIn only: the items in the "Final-message items" section of `references/linkedin.md` (archetype and the signal it targets, visual suggestion, numbers without a baseline)
- Medium only: the items in the "Final-message items" section of `references/medium.md` (archetype and game, packaging, visual plan, numbers without a baseline, publish settings, spin-off idea)
- X only: the number of posts and the angle of each, and whether the draft supported only one angle
- Images: if `image_prompts.md` was written, its path, any image to build in a chart or diagram tool instead, and for X any shortfall against the requested count; if images were not requested, one line: "Want AI image prompts for this post? Ask with the number of images."
