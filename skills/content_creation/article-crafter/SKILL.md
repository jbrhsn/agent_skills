---
name: article-crafter
description: Turn a source draft (draft.md by default) into a platform-native LinkedIn post, Medium article, or a set of 2-5 X posts in the author's voice, plus optional AI image prompts for them. Also rates a finished post's virality and shareability for its platform in a report, and rewrites the post from it. Also mines rough notes into platform-independent post ideas, one folder per idea with a draft.md scaffold for the author to fill in, fitted to the series when the target folder holds series.md; with no notes, it first asks the author brainstorming questions about their own experience and mines the answers. Use when asked to write, rewrite, or adapt a draft for LinkedIn, Medium, or X, to write image prompts for such a post, to rate, score, or review a post's virality, shareability, or reach, or to improve a post from that review, to mine notes for post or writing ideas, or to brainstorm post ideas. Not for product or feature ideas (use spec-plan) or learning roadmaps (use create-learning-repo).
---

# Article Crafter

Turns a source draft into `linkedin_post.md`, `medium_article.md` (plus `medium_notes.md`, the author's publishing guide), or `x_posts.md` (2-5 distinct posts by default, each with posting notes) in the draft folder, written in the voice defined by the project's `voice.md`. When the request mentions images, it also writes `image_prompts.md` there: prompts for generating the post's images with an AI image model.

It also mines rough notes, or the author's answers to brainstorming questions, into post ideas for the author to draft, and rates a finished post's virality and shareability, then rewrites it from that review on request (see "Modes").

**Out of scope:** other platforms (Substack, newsletters, blogs, Threads, Bluesky) and proofreading. For another platform, tell the user this skill supports only LinkedIn, Medium, and X, and continue with ordinary writing help if they still want it. For proofreading, edit normally without this skill.

## Modes

- **Idea mining:** the user asks to mine notes, or to come up with or brainstorm post or writing ideas, with or without notes. Read `references/idea-mining.md` in full and follow it. If the user gives no notes, also read `references/idea-prompts.md`: it asks the author questions and saves the answers as notes. Skip everything below; none of it applies. Mining never writes a post, even if the request also asks for one: the author writes the draft first, so say that in the final message.
- **Review:** the user asks to rate, score, evaluate, or review an existing post for virality, shareability, or reach, to make an existing post more viral or shareable, or to rewrite a post from such a review. Read `references/virality.md` in full and follow it; it points back to this file only where it needs to. A request to make a post better ("more shareable", "more viral") wants the rewritten post, so it runs Review and then Improve in the same turn; a request only to rate or review stops after Review. Proofreading or fact-checking a post is not a review.
- **Writing:** every other request. Follow the rest of this file. Loose notes the user asks to turn into a post are a source draft, not a mining request.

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

## Idea scaffolds

Idea mining leaves a `draft.md` with a `## Your draft` heading. When the source draft has that heading:

- Only the text under the heading is the source draft. Everything above it is direction: never treat it as the author's facts, and never copy it into the post.
- If nothing is written under the heading, the draft does not exist yet. Ask the user to write it under `## Your draft`, and write no output.
- A `**For:**` line that names a specific reader and what they should do makes audience and goal known at step 4.
- A `**Shapes:**` line suggests a structure. Use it only if the author's text fills it; the platform file's archetype choice still decides.
- A `**Series:**` line means the post belongs to a series. At step 7, read `series.md` from the parent of the draft folder and follow it. It gives direction, not facts about the author; the series name and number may appear in the post. It wins over platform formatting defaults, but not over a hard character limit or the truth rule. If `series.md` is missing, use the line alone and say so in the final message.
- In a series, also read the hook of the same platform's output (the highest `_v` copy) in the two sibling folders numbered just before this one, if they exist. The hook is the first line of a LinkedIn post, the `# ` headline of a Medium article, or the first line inside Post 1's code block in `x_posts.md`. Where `series.md` sets an opener such as "Day 12 of ...:", the hook is what follows it, on the same line or the next. Give this piece's hook (for X, Post 1's) a category neither of them used (`core-principles.md` section 3), so the series keeps its format but varies its openings.

A draft without that heading is an ordinary draft.

## Output mapping

| Target   | File               | Reference to load        |
|----------|--------------------|--------------------------|
| LinkedIn | `linkedin_post.md` | `references/linkedin.md`, then only the chosen archetype's section of `references/linkedin-archetypes.md` |
| Medium   | `medium_article.md` and `medium_notes.md` | `references/medium.md`, then `references/medium-publishing.md` at step 9 |
| X        | `x_posts.md`       | `references/x.md`        |

Image prompts, when requested, go in `image_prompts.md` (reference: `references/images.md`). A virality review goes in `<post stem>_virality.md` beside the post, and its rewrite in the post's next `_v` copy (reference: `references/virality.md`).

If a file this skill writes (an output file, `image_prompts.md`, or `notes.md`) already exists in the draft folder, do not overwrite it. Save as `<name>_v2.md` (then `_v3`, and so on) and say so. Example: `x_posts_v2.md`. Medium's two files share one suffix, the lowest one free for both, so they stay paired: `medium_article_v2.md` with `medium_notes_v2.md`.

## Workflow

If a branch below is unclear, read `references/examples.md` for thirteen worked runs.

Steps 1-5 can each require a question. Collect every question from steps 1-5 and ask them in one message, then wait. Steps 4 and 5 need a draft that has been read; skip them if step 1 found none. If you cannot ask interactively (non-interactive run), list the step 1-3 questions in your final message and write the step 4-5 questions to `notes.md` in the draft folder, then stop.

1. **Source draft.** Use the file the user named, else `draft.md` in the project root. If neither exists, ask the user which file to use as the source draft, or to write an initial draft first. If it has a `## Your draft` heading, apply "Idea scaffolds" above. Done when the source draft is read in full.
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
5. **Gap check.** Read `references/core-principles.md` and apply its "Gap check" section to the source draft. If the draft is thin, ask the user up to 5 short, specific questions. Do not invent anything. Test every condition: a story where everything went as planned is thin even when it has good numbers, so ask what went wrong or nearly did instead of writing. Done when the draft passes, or when the user has answered (treat answers as source material alongside the draft).
6. Load ONLY the target platform's reference file. Do not read the other two. For LinkedIn, once its Step 1 picks the archetype, also read only that archetype's section of `references/linkedin-archetypes.md` (and its "Niche notes" when `voice.md` places the author in data, AI, or Web3).
7. Write the piece using `core-principles.md`, the platform file, `voice.md`, and the audience and goal. Start from the draft's own sentences and rewrite only what fails a named rule (core-principles section 9). For LinkedIn, a draft paragraph is never pasted in as one line: lay it out as Step 6 of `linkedin.md` says, which keeps the author's words. For X, `references/x.md` sets the post count (by default 2-5, one per distinct angle in the draft) and the note block under each post; where it is stricter than core-principles on hook length, follow it.
8. Open `references/quality-control.md` with your file-reading tool (never run the checks from memory), then run them. Fix failures. Maximum 2 revision passes. If it still fails, deliver anyway and list the failures in your final message. For X, run the checks on every post.
9. Write the output file in the draft folder. For LinkedIn and X, then run `python3 scripts/check_output.py <path to the file>` from this skill's folder, fix what it reports (LinkedIn: split lines, do not rewrite; X: shorten the hook) and run it again, at most 2 times; if Python is unavailable, check the lengths by eye. For Medium, then read `references/medium-publishing.md` in full and write `medium_notes.md` from the finished article as it directs. Done when the file exists at `<draft folder>/<output name>`, and for Medium when both files exist.
10. **Images (only if requested with a count of 1 or more).** Read `references/images.md` in full. Write the prompts from the finished post, run that file's pre-save checklist, fix failures (maximum 2 passes), and write `image_prompts.md` in the draft folder. Done when the file holds exactly the requested number of prompts, or for X one per post if `x_posts.md` has fewer posts than that.

## Rules

- Never invent statistics, quotes, results, names, or personal experiences. Example content in the voice template is not the author's; never use it.
- Never work out a new figure from the draft's numbers (a count, total, ratio, or duration it does not state), in the piece or as a suggestion in chat.
- Preserve the author's claims and voice. Improve delivery, not meaning.
- If the user asks to make the piece "undetectable", "human-sounding", or able to pass an AI detector, apply core-principles section 9 and nothing more: no evasion tricks. Tell them no method guarantees a detector pass, and that their own wording and version history are the reliable defence.
- The output file contains publishable text only: no scores, notes, or commentary. Two exceptions: in `x_posts.md`, each post sits in its own code block, and the note block `references/x.md` defines (job, evidence to attach, image, warm-up search) sits outside the code block; and `medium_notes.md` is guidance only, never publishable text, beside a clean `medium_article.md`; a `_virality.md` report is guidance only, beside an unchanged post. Notes never contain facts the draft does not support.
- Gaps, caveats, and unsupported claims go in your final chat message, not the file.
- Write only the requested platform unless the user asks for several.
- If several are requested, finish and quality-check each one independently.

## Final message (keep it short)

Review mode uses the final message `references/virality.md` sets, and idea mining the one in `references/idea-mining.md`. After writing a post, fill these lines in this order. Drop a line that does not apply to the platform or has nothing to report, except the last one.

1. **Saved:** the output path, relative to the project root.
2. **Gaps:** unsupported claims or factual gaps, and any mismatch between the draft's topic and the expertise in `voice.md`.
3. **Failed checks:** quality checks still failing after revision.
4. **Rewrite these yourself:** up to 3 paragraphs that are mostly new wording (first few words each).
5. **Platform:**
   - LinkedIn: every item in the "Final-message items" section of `references/linkedin.md`. The first is the archetype and its signal, followed by the caveat that archetype's section asks for after the words "Final message:", if it has one, as your own sentence without those words.
   - Medium: the path of `medium_notes.md`, its first-choice publication, and its paywall decision, in one line; everything else for publishing is in that file.
   - X: the number of posts and the angle of each. If the draft supports only one angle, say "The draft supports only one angle".
6. **Images:** if `image_prompts.md` was written, its path, any image to build in a chart or diagram tool instead, and for X any shortfall against the requested count. Otherwise end with exactly this line: "Want AI image prompts for this post? Ask with the number of images."
