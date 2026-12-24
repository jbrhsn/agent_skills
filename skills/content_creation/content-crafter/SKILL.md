---
name: content-crafter
description: Turns a draft (draft.md by default) or just a topic into a LinkedIn post, Medium article, set of X posts, or YouTube video package in the author's voice, interviewing them when it lacks their experience. The YouTube flow writes a clean voice-ready script, visual direction (on-camera, faceless, or Shorts), and SEO with rated titles, thumbnail concepts, description, and chapters. Also writes AI image prompts for posts, rates a post's virality and rewrites it from that review, and mines rough notes or brainstorming answers into post ideas. Use when asked to write, rewrite, or adapt content for LinkedIn, Medium, X, or YouTube; to write a video script, voiceover, shot list, YouTube title, description, or thumbnail idea; to make a piece read like a story; to rate or improve a post's virality, shareability, or reach; or to mine notes or brainstorm for post or video ideas. Not for product or feature ideas (use spec-plan), teaching chapters (use author-chapter), or learning roadmaps (use create-learning-repo).
---

# Content Crafter

## Outcome

A piece the author would publish under their own name without rewriting it: `linkedin_post.md`, `medium_article.md` with `medium_notes.md` (the author's publishing guide), or `x_posts.md` (2-5 distinct posts by default, each with posting notes), saved in the draft folder and written in the voice `voice.md` defines. When the request mentions images, also `image_prompts.md`. The final chat message names any gap the draft could not fill.

For YouTube, the output is three files: `youtube_script.md` (spoken words only), `youtube_visuals.md`, and `youtube_seo.md`.

The same skill mines notes into post ideas, and rates a finished post's virality and then rewrites it on request (see "Modes").

**Out of scope:** other platforms (Substack, newsletters, blogs, Threads, Bluesky) and proofreading. For another platform, say this skill supports only LinkedIn, Medium, X, and YouTube, and help with ordinary writing if the user still wants it. Proofread without this skill.

## What a good piece looks like

- **Only this author could have written it.** It rests on something they did or believe. A model given only a topic writes the average of what already exists, so when the source has no trace of them, ask before writing (step 5).
- **It is the author's piece, sharpened.** The draft's sentences survive wherever they already work, and every change has a reason a reader would feel. The author should recognise every claim and most of the wording.
- **One reader, one point.** You can name the reader (a role in a situation), the single thesis, and the person that reader would forward it to.
- **The hook is a specific, true claim or scene from the draft**, and the body pays it off. A weaker true hook beats a stronger one that stretches the draft.
- **Substance carries it.** Concrete details, first-hand moments, the cost of what went wrong, the limits the author names. Specifics make a post shareable; adjectives don't.
- **It makes the reader feel something true.** Where the material holds a real moment, the reader stands in it and wants to know what happens next (see "Story check").
- **It is native to the platform.** Shape, length, format, and close follow the platform file, which holds research on what earns reach there.

Mediocre moves to avoid: smoothing the author into generic "LinkedIn voice"; padding a thin draft with plausible detail; opening with a question, a definition, or a formula hook; a recap ending or engagement bait; adding a statistic or a deadline for persuasion; rewriting good sentences just to make them sound different.

## Firm rules

These protect the author's name and work. Everything else in this skill is a default you can depart from when the draft gives you a reason.

- **Truth.** Never invent statistics, quotes, results, names, or experiences, and never work out a new figure (a count, total, ratio, or duration) from the draft's numbers, in the piece or in chat. Example content in the voice template is not the author's. A teaching video may use made-up example numbers when they are plainly an example. When a check would need material the draft lacks, ask or report the gap; don't fill it.
- **Meaning.** Keep the author's claims no stronger and no weaker than the draft supports. Improve delivery, not meaning.
- **The author's files.** Never change or delete anything already in the source draft. You may only append to its end: the author's answers, corrections, and sourced research, as "Adding to the draft" in `references/author-interview.md` describes. Never overwrite a file this skill wrote earlier: save the next `_v2`, `_v3` copy instead (see "Output mapping").
- **Clean output.** The output file holds publishable text only (exceptions under "Output mapping"). Caveats, scores, and gaps go in the final chat message.
- **No detector evasion.** If asked to make a piece "undetectable" or "human-sounding", apply core-principles section 9 and nothing more: no typos, synonym swaps, odd characters, or humanizer rewording. Say no method guarantees a detector pass, and that the author's own wording and version history are the reliable defence.

## Modes

- **Idea mining:** the user asks to mine notes, or to come up with or brainstorm post or writing ideas, with or without notes. Read `references/idea-mining.md` in full and follow it; with no notes, also read `references/idea-prompts.md`, which asks the author questions and saves the answers as notes. Nothing below applies. Mining never writes a post, even if the request asks for one: the author writes the draft first, so say that in the final message.
- **Review:** the user asks to rate, score, or review a post for virality, shareability, or reach, to make a post more viral or shareable, or to rewrite a post from such a review. Read `references/virality.md` in full and follow it. "Make it more shareable" wants the rewritten post, so run Review and then Improve in the same turn; "rate it" stops after Review. Proofreading or fact-checking a post is not a review.
- **YouTube:** the user asks for a video, script, voiceover, Short, shot list, or YouTube title, description, or thumbnail, or to review a video script. Read `references/youtube.md` in full and follow it; it sends you to `references/youtube-production.md` for the visuals and SEO files. The user drives this flow: offer options, then do what they choose. The firm rules, "File locations", and "Idea scaffolds" still apply; the workflow and final message below don't, because rules for posts make stiff narration.
- **Writing:** every other request, including loose notes the user asks to turn into a post, and a finished post the user wants told as more of a story (the post, plus its draft if there is one, is then the source). Follow the rest of this file.

## Story check

Run this on everything the skill writes, including videos and images. Ask what a story would do for this reader, then pick a level:

| Level | When | Example |
|---|---|---|
| **Spine** | Someone changed, and that change is the point | A near-miss, a career move, a personal essay |
| **Touch** | The point is information, but one real moment makes it matter or proves it | An explainer that opens on the bug behind it |
| **None** | A story would delay what the reader came for, or the moment has nothing to do with the point | A checklist, a resource drop, a one-line joke |

- Lean towards Touch when the source holds a first-hand moment: people remember the moment and carry the point with it. The test is removal: if the piece is just as clear and convincing without the story, choose None.
- For Spine or Touch, read `references/storytelling.md` before writing. When the source has the event but not the moment (what the author saw, said, or did), ask for it as one of the questions you are already sending. If no moment comes back, drop a level; never invent one.
- The level never overrides the archetype or format the platform file picks. It decides how that shape is told.
- The user decides. If they ask for a story, or for none, do that.

## File locations

- **Project root:** the root of the current Git repository, or the working directory outside one.
- **Content home:** `<project root>/content-creation/` when that folder exists, else the project root. Repos laid out by the `spec-plan` skill keep docs, code, and content in separate top-level folders, and the author's writing belongs with the content, not beside the code.
- **Draft folder:** the directory holding the source draft, however deep. For `posts/2026/launch/draft.md` it is `posts/2026/launch/`.
- Everything this skill writes goes in the draft folder: the output, its `_v` copies, `image_prompts.md`, `notes.md`, and the three `youtube_*.md` files.
- `voice.md` is the one exception: it always lives in the content home, so it survives across drafts. Never look for it in, or copy it into, the draft folder. If `content-creation/` exists but `voice.md` is only at the project root (an older layout), read it from there and suggest moving it; never copy it.

## Inputs

- **Source draft** (required): the file the user names, else `draft.md` in the content home. With only a topic, the author's interview answers become the draft (step 5).
- **`voice.md`** in the content home (required). The template at `assets/voice.template.md` is not the author's voice; never read it as one.
- **Target platform:** LinkedIn, Medium, or X (required).
- **Audience and goal:** who the piece is for (a role in a situation) and what that reader should think, do, or save afterwards. From the request, else the draft; step 4 asks for what is missing.
- Optional: length and other constraints.
- **Images**, only when the request mentions images, pictures, visuals, a cover, or image prompts: how many (step 3 asks if missing) and the image model (FLUX or Stable Diffusion get an extra prompt version).

## Idea scaffolds

Idea mining leaves a `draft.md` with a `## Your draft` heading. When the source draft has that heading:

- Only the text under the heading is the source draft. Everything above it is direction, never the author's facts, and never copied into the post.
- Sections this skill appends (`## From the author`, `## Corrections`, `## From research`) sit under the heading, so they are part of the source draft.
- If nothing is under the heading, the draft does not exist yet: treat it as only a topic. Run the full interview, starting from the scaffold's "What to add" questions, and append the answers there. If the author would rather write the draft themselves, wait for it.
- A `**For:**` line naming a specific reader and what they should do makes audience and goal known at step 4.
- A `**Shapes:**` line suggests a structure. Use it only if the author's text fills it; the platform file's archetype choice still decides.
- A `**Series:**` line means the post belongs to a series. At step 7, read `series.md` from the parent of the draft folder and follow it. It gives direction, not facts; the series name and number may appear in the post. It wins over platform formatting defaults, but not over a hard character limit or the truth rule. If `series.md` is missing, use the line alone and say so.
- In a series, read the hook of the same platform's output (the highest `_v` copy) in the two sibling folders numbered just before this one, if they exist: the first line of a LinkedIn post, the `# ` headline of a Medium article, or the first line inside Post 1's code block in `x_posts.md`. Where `series.md` sets an opener such as "Day 12 of ...:", the hook is what follows it. Give this piece's hook (for X, Post 1's) a category neither used (`core-principles.md` section 3), so the series keeps its format but its openings don't go stale.

A draft without that heading is an ordinary draft.

## Output mapping

| Target   | File               | Reference to load        |
|----------|--------------------|--------------------------|
| LinkedIn | `linkedin_post.md` | `references/linkedin.md`, then only the chosen archetype's section of `references/linkedin-archetypes.md` |
| Medium   | `medium_article.md` and `medium_notes.md` | `references/medium.md`, then `references/medium-publishing.md` at step 9 |
| X        | `x_posts.md`       | `references/x.md`        |
| YouTube  | `youtube_script.md`, `youtube_visuals.md`, `youtube_seo.md` | `references/youtube.md`, then `references/youtube-production.md` |

Image prompts go in `image_prompts.md` (`references/images.md`). A virality review goes in `<post stem>_virality.md` beside the post, and its rewrite in the post's next `_v` copy (`references/virality.md`).

If a file this skill writes already exists in the draft folder, save `<name>_v2.md` (then `_v3`) and say so. Medium's two files share one suffix, the lowest free for both, so they stay paired: `medium_article_v2.md` with `medium_notes_v2.md`. YouTube's three files do the same.

`references/storytelling.md` is loaded alongside any of these when the story check gives Spine or Touch.

Exceptions to clean output: in `x_posts.md` each post sits in its own code block, with the note block `references/x.md` defines (job, evidence to attach, image, warm-up search) outside it. `medium_notes.md`, `youtube_visuals.md`, `youtube_seo.md`, and `_virality.md` reports are guidance, never publishable text. Notes never state facts the draft does not support.

## Workflow

`references/examples.md` has nineteen worked runs; read it when a branch below is unclear.

Steps 1-5 may each need a question. Ask them all in one message, then wait; steps 4 and 5 need a draft that has been read. In a non-interactive run, list the step 1-3 questions in the final message, write the step 4-5 questions to `notes.md` in the draft folder, and stop. With only a topic there is no draft folder yet, so put the interview in the final message and create nothing but `voice.md`.

1. **Source draft.** The file the user named, else `draft.md` in the content home. If the request gives a topic and neither exists, or `draft.md` is plainly about something else, carry on with only a topic: the interview at step 5 supplies the draft. If there is no topic either, ask what the piece is about. If it has a `## Your draft` heading, apply "Idea scaffolds". Read it in full.
2. **Voice.** Read `voice.md` from the content home in full. If it is missing, copy `assets/voice.template.md` there, say you created it, and ask the user to fill it in. If its title still contains `TEMPLATE`, it is unfilled: ask the user to fill it in and remove `TEMPLATE`. Don't write without a filled voice profile; the piece would come out in a generic voice.
3. **Platform and images.** If the user named no platform, ask. If they mentioned images without a number, ask how many, offering the options from the "Image count" table in `references/images.md` (read only that table now). Ask nothing about images they did not mention. Non-interactive: use the recommended count and say so.
4. **Audience and goal.** Audience is known when the request or draft names a specific reader group: a role, a type of team, or a situation ("data teams weighing a cluster upgrade"). "Everyone" and "professionals" don't count. Goal is known when either states what the reader should think, do, or save, or the draft closes with explicit advice to a named reader. For each that is missing, offer your top 3 suggestions, best first and marked "(recommended)", plus "Other (tell me)", built only from what the draft says. Treat the answers as direction, not new facts about the author. When step 5 calls for the full interview, replace these option questions with one stated assumption the user can correct.
5. **Author and gap check.** First look for the author in the source: an experience of theirs, and a point of view. If either is missing, read `references/author-interview.md` and follow it: the full interview (about 5 short questions and 2-3 open ones) when both are missing or there is only a topic, else a question or two for the missing one. Then read `references/core-principles.md` and apply its "Gap check" to the draft. If the draft is thin, ask up to 5 short, specific questions rather than writing around the gap. Test every condition: a story where everything went to plan is thin even with good numbers, so ask what went wrong or nearly did. The full interview replaces these questions, so fold any gap into it. Append the answers to the draft, with any correction or research ("Adding to the draft" in `references/author-interview.md`), then re-read the file and write from it alone. Also run the "Story check"; if it needs a moment the draft lacks, ask for it in the same set.
6. **Load the platform file**, and only that one: the other two would pull the piece toward the wrong platform. For LinkedIn, once its Step 1 picks the archetype, read only that archetype's section of `references/linkedin-archetypes.md`, plus its "Niche notes" when `voice.md` places the author in data, AI, or Web3.
7. **Write** from `core-principles.md`, the platform file, `voice.md`, the audience and goal, and `references/storytelling.md` for Spine or Touch. Start from the draft's own sentences and rewrite only what fails a named rule (core-principles section 9). On LinkedIn, lay a draft paragraph out as Step 6 of `linkedin.md` describes rather than pasting it as one line. On X, `references/x.md` sets the post count and the note block under each post, and its hook length wins over core-principles.
8. **Check.** Open `references/quality-control.md` and run its checks against the file's text, not from memory: remembered checklists drift, and the hard gates are where drift costs the author. On X, check every post. Fix failures. A check that can't pass without new material goes in the final message.
9. **Save** the output in the draft folder. For LinkedIn and X, run `uv run <skill-dir>/scripts/check_output.py <output file>` and fix what it reports (LinkedIn: split lines, don't rewrite; X: shorten the hook or post; ignore the length report when the user asked for a long post or article); without uv, check lengths by eye. For Medium, read `references/medium-publishing.md` in full and write `medium_notes.md` from the finished article.
10. **Images**, only if requested with a count of 1 or more. Read `references/images.md` in full, write the prompts from the finished post, run its pre-save checklist, and save `image_prompts.md`: the requested number of prompts, or for X one per post if there are fewer posts than that.

Write only the requested platform. When several are requested, write and check each one on its own.

## Final message

Review, idea mining, and YouTube use the final message their reference sets. After writing a post, give these lines in order, short, dropping any with nothing to report except the last:

1. **Saved:** the output path, relative to the project root, and in one short line how story was used and why ("Story: opens on the failed restore; the rest stays a how-to"), so the author can ask for more or less. If you added to the draft, name the file and what was added ("Added your answers and one correction to `draft.md`").
2. **Gaps:** a piece that reads as general because the author skipped the interview, facts corrected against the draft, unsupported claims, factual gaps, and any mismatch between the draft's topic and the expertise in `voice.md`.
3. **Failed checks:** quality checks still failing.
4. **Rewrite these yourself:** up to 3 paragraphs that are mostly new wording (first few words each), so the author can put them in their own words.
5. **Platform:**
   - LinkedIn: every item in "Final-message items" of `references/linkedin.md`. The first is the archetype and its signal, then the caveat that archetype's section gives after "Final message:", if any, in your own words.
   - Medium: the path of `medium_notes.md`, its first-choice publication, and its paywall decision, in one line.
   - X: the number of posts and the angle of each, or "The draft supports only one angle".
6. **Images:** if `image_prompts.md` was written, its path, any image better built in a chart or diagram tool, and for X any shortfall against the requested count. Otherwise end with exactly: "Want AI image prompts for this post? Ask with the number of images."
