# article-crafter

Turns a finished source draft into a platform-native piece in the author's own voice: `linkedin_post.md`, `medium_article.md` with a `medium_notes.md` publishing guide, or `x_posts.md`, written next to the draft. It also rates a finished post's virality and shareability and rewrites it from that review.

## How it works

1. Finds the source draft: the file you name, otherwise `draft.md` in the project root (the Git repository root, or the working directory outside a repository). If there is none, it asks which file to use or asks you to write an initial draft. The draft is never modified.
2. Reads `voice.md` from the project root. If it is missing, it copies the template there and asks you to fill it in; if the title still says `TEMPLATE`, it asks you to finish it. It does not write until the voice profile is filled.
3. Checks that the audience and the reader's goal are known. If the request and the draft name neither a specific reader group nor what the reader should do afterwards, it asks with options: its top 3 suggestions, built only from the draft, plus "Other".
4. Runs a gap check: if the draft lacks a clear thesis, concrete specifics, or a real story or example, it asks up to 5 short questions instead of inventing content. All questions go out in one message; non-interactive runs write the audience and gap questions to `notes.md` and stop.
5. Loads only the target platform's reference (for LinkedIn, also only the chosen archetype's section of `references/linkedin-archetypes.md`), then writes using `core-principles.md`, that reference, `voice.md`, and the audience and goal.
6. Runs `quality-control.md` checks with at most two revision passes, then writes the file. For LinkedIn and X it then runs `scripts/check_output.py` to catch over-long lines and hooks.
7. Only if you asked for images: writes `image_prompts.md` next to the post, one prompt per image, built from the finished post. If you mention images without a number, it asks how many (with options per platform). Prompts target ChatGPT/GPT Image and Gemini; name FLUX or Stable Diffusion in the request to get a version for that model too. Prompts favour stylised illustrations and metaphors over photoreal people or events, and charts with numbers are flagged to build in a real chart tool, since image models often get data wrong. If you did not ask, the final message offers it in one line.

Every file the skill writes (the output, `_v2` copies, `image_prompts.md`, and `notes.md`) goes in the folder that holds the source draft, however deeply nested; for `posts/2026/launch/draft.md`, outputs land in `posts/2026/launch/`. `voice.md` is the one exception and always lives at the project root.

An existing output or `notes.md` file is never overwritten; a `_v2`, `_v3` copy is saved instead. The output contains publishable text only, and caveats go in the final chat message.

Scope: LinkedIn feed posts only; LinkedIn articles and newsletters are not supported yet.

On LinkedIn, the skill first picks one of seventeen archetypes in two stages: the family your draft's point rests on (world, argument, thing, or story), then the first archetype in that family your draft can fill in full. The archetypes are news plus twist, news or case to lesson, observation plus punchline, community provocation, contrarian with maths, pattern repetition, resource drop, project showcase, hidden gem, offer or call, checklist or roadmap, explainer or reference, lesson from a career move, near-miss to what I built, struggle to reframe, fear then reassurance, and plain problem-solution-proof-reframe. When a draft fits two families, your goal breaks the tie: reactions, comments, saves, reposts, or leads. The archetype sets the skeleton, the close, and the signal; the agent reads only that archetype's section of `references/linkedin-archetypes.md`. Every post runs on hook, named tension, payload, one quotable turn line, and one close. The first line aims for 12 words or fewer without losing its specific noun or number, and is never a question; the post carries at least two concrete specifics where your draft has them, the limits your draft names, and a disclosure of your interest in any product it mentions. Hype claims ("X is dead") appear only if your draft makes them, qualified by line 3, and keyword-comment asks ("comment Interested") are never used. Posts run as long as the substance needs, up to the 3,000-character cap, with no hashtags unless your `voice.md` lists them (then up to 5). The final message names the archetype and its signal, suggests the saveable image (diagram, screenshot, chart) your draft supports, and gives one metric to watch. The rules come from two November 2026 teardowns, 297 posts by big AI and data creators and 20 posts by small accounts in data, AI, and Web3, in `references/linkedin.md`.

After you publish on LinkedIn, record the goal and archetype before posting, then at 24 hours and 7 days note impressions, reactions, comments, reposts, saves, profile views, follower change, and messages. Engagement ratio is (reactions + comments) ÷ followers; in the small-account sample, 5% was good and 15% a breakout. Every 10 posts, rank them by the goal metric, keep the top 3 archetype and hook combinations, and drop the bottom 3. A workable weekly mix is three posts: one authority post (contrarian with maths, news to lesson, career-move lesson), one relatable post (struggle to reframe, observation plus punchline), and one asset (resource drop, near-miss to what I built). Judge offers and showcases by messages and profile views, not comment count.

On X, the default is `x_posts.md`: 2-5 short or medium posts (each under 1,200 characters), one per distinct angle in your draft, each with its own hook type, structure, and closer (from the November 2026 X playbook in `references/x.md`). Every post sits in its own code block, so it copies cleanly, and a note block under it gives the post's job, the evidence to attach from your draft, a suggested image, and a warm-up step: search X for a term from the post's topic, engage with the 2-3 most recent posts, then post. It gives no posting times. A single post, a short post (280 characters), a long post, or an X article is written only when you ask for it explicitly; threads are out of scope.

On Medium, the skill first picks one of twelve archetypes from what your draft contains (news plus your own test, incident explainer, first-person experiment, everyday-analogy explainer, data story, builder's tutorial, numbered reference, correction, named paradox, personal essay, contrarian take, or plain claim-proof-takeaway). The archetype sets the shape, the headline pattern, and the game the piece is built for: conversation, saves, authority, or a news moment, which in turn sets the ending. Headlines make a claim, are never questions, and open with "I" only for a first-person experiment. Openings start on a concrete moment, never a definition; limits get their own section; a Resources list appears only with sources your draft gives. `medium_article.md` holds only the headline, subtitle, and body. `medium_notes.md` is your publishing guide: the publication to submit to and a fallback (from 15 AI, Data, and Web3 publications, filtered by remit, length minimum, evidence bar, and terms), how to submit, whether to paywall and where the friend link goes, the SEO title, slug, description, and five tags, a visual plan, a pre-submit checklist (including the paragraphs to rewrite in your own words and AI disclosure), after-publishing steps, and follow-up ideas for a series. The rules come from two November 2026 teardowns of top Medium stories and publication guidelines, in `references/medium.md` and `references/medium-publishing.md`; publication rules change, so the notes link each guideline to re-read.

On every platform, the hook is picked from five candidates drawn from at least three hook categories (number, result, cost, command, contrarian, revelation, scene, explainer, shared belief), each allowed only when your draft holds what it needs, and scored for being specific, relevant, tense, promising, and brief. Formula hooks such as "Unpopular opinion:" and "POV:" are banned. Stories keep your when, where, and conflict, and a story with no conflict counts as a thin draft. Feature and step lists lead with what each item does for the reader, where your draft says. Persuasion principles (loss aversion, social proof, anchoring, scarcity, and others in `core-principles.md` section 10) only arrange what your draft holds; they never add a count, deadline, or testimonial. In a series, each post's hook category differs from the two before it.

## Virality review

Asking to make a post "more shareable" or "more viral" reviews it and rewrites it in one go; asking only to rate or review writes the report and stops.

Ask the skill to rate a finished post ("How shareable is `linkedin_post.md`?") and it writes `linkedin_post_virality.md` beside it, without touching the post. Any post works, including one the skill did not write; with no source draft, the post is the only fact source.

- **Rating:** 10 components (hook, follow-through, tension, substance, proof and limits, shareability, quotable turn, close, archetype fit, platform format), each rated Strong, Present, Weak, or Missing against the rules in that platform's reference file, with a quote as evidence. Strong scores 2, Present 1.5, Weak 0.5, Missing 0; the total out of 20, halved and rounded down to the nearest half point, is the score out of 10, with a band: Ready, Close, Needs work, or Not ready. Reach-killers (question openers, bait, unlisted hashtags, unqualified hype, AI phrasing, claims the draft does not hold) cap the band at Needs work.
- **It is not a forecast.** The rating measures how much of what the platform research links to reach the post already has; it never predicts views.
- **Findings:** what works, what is missing, and up to 8 improvements, reach-killers first, then any failure, number, or limit from your draft that the post left out. A fix marked Ready uses only your post's or draft's own words and numbers; one marked Needs you asks you for the missing fact instead of inventing it.
- **Rewrite:** ask "Rewrite the post from the review" and it asks the Needs you questions in one message (or skips them if you say so), applies the fixes, keeps every other sentence, and saves `linkedin_post_v2.md`. It does not re-rate the rewrite; ask for a new review if you want one.

X files are rated post by post, plus a check across the set; Medium reviews rate `medium_article.md`, and a rewrite also writes the paired notes.

## Idea mining

Before there is a draft, the skill can mine rough notes for ideas. Point it at the notes and a target folder, and it creates one folder per idea, each with a short `draft.md`: a title, a brief of the idea, its angle, who it is for, a quote from your notes, and 2-3 questions on what to add (a story, a number, a mistake). You write the draft under `## Your draft`, then ask for LinkedIn, Medium, or X as usual.

- **Platform independent:** an idea is a base idea, and the platform is chosen when you adapt your draft.
- **The count follows the notes:** rich notes can give 10-15 ideas, thin ones 1-3. It never pads, and a number you give is a ceiling.
- **Series:** if the target folder holds `series.md` (for example, 100 Days of Data and AI), ideas are fitted to it, existing ideas are not repeated, and any numbering continues. The file is free-form and yours; the skill never creates or edits it. Later, a post written from one of those drafts follows `series.md` too.
- **No notes? It brainstorms with you:** it asks 5-8 questions about your own experience with the topic (your worst mistake, the question people ask you most, a belief your work contradicts), saves your answers verbatim to `brainstorm.md` in the target folder, and mines those. It never invents ideas from a topic or `series.md` alone; every idea traces back to something you wrote or said.
- **Each idea gets a category** (lessons, mistakes, myths, how-to, and so on) in the final message, so you can see whether a batch leans one way, and a `**Shapes:**` line suggesting the one or two structures your notes could fill.
- **Your text only:** when it adapts a filled-in `draft.md`, only what you wrote under the heading counts as source. If you wrote nothing, it asks you to.

## Voice profile

`voice.md` belongs to your project, not to this skill. Keep it in the project root so it survives skill syncs, which replace the skill folder at every destination. The skill ships only the blank template at `assets/voice.template.md`.

Hashtags are off unless your profile lists them. If your `voice.md` came from an older template, it has no field for them: add a `## Hashtags I use (LinkedIn)` section with up to 5 tags if you want them.

## AI detection

The skill keeps the output close to your own draft: it reuses your sentences where they already work, rewrites only what fails a named rule, adds no new ideas or padding, keeps your punctuation, and avoids the phrasing readers recognise as AI. It never uses evasion tricks (typos, synonym swaps, odd characters, humanizer rewording), because current detectors are not fooled by them and they can raise false flags on genuine text. The final message lists the paragraphs that are mostly new wording so you can rewrite them yourself.

No method guarantees a detector pass. What protects you best:

- Write the draft yourself in a tool with version history, and keep your notes and sources. They convince a reviewer more than any score.
- Do not run the output through a humanizer or a second AI to "fix" it. If a section gets flagged, rewrite that section by hand.
- If a client or publisher runs a detector, check full-length text with the tool they use, not a free tool on a short snippet. Short posts are unreliable in every detector.
- Fact-check anything the skill touched before publishing.
- Agree with clients in writing what AI help is allowed, and decide on disclosure from your agreements, not from reach.

## Files

| File | Purpose |
|---|---|
| `SKILL.md` | Agent-facing workflow and rules |
| `assets/voice.template.md` | Blank voice profile, copied to the project root when `voice.md` is missing |
| `assets/idea-draft.template.md` | The `draft.md` scaffold written for each mined idea |
| `scripts/check_output.py` | Stdlib-only check of line and paragraph length in a LinkedIn post, hook length in X posts, and word count in an idea scaffold; the agent runs it after writing |
| `references/core-principles.md` | Shared writing principles and the gap check |
| `references/linkedin.md`, `medium.md`, `x.md` | One profile per platform, loaded one at a time |
| `references/linkedin-archetypes.md` | One section per LinkedIn archetype (skeleton, hooks, close, proof, image, pitfalls) plus niche notes; only the chosen archetype's section is read |
| `references/medium-publishing.md` | Medium publications, paywall, story settings, and the `medium_notes.md` layout, loaded after a Medium article is written |
| `references/quality-control.md` | Pass/fail checks run before delivery |
| `references/images.md` | Image-prompt rules and file layout, loaded only when images are requested |
| `references/virality.md` | Virality review and the rewrite from it: components, scoring, report layout, loaded only in Review mode |
| `references/idea-mining.md` | Idea-mining steps, the idea tests, and scaffold rules, loaded only when mining |
| `references/idea-prompts.md` | Brainstorming steps and the prompt bank, loaded only when mining with no notes |
| `references/examples.md` | Thirteen worked runs: normal, thin draft, missing setup, X format choice, audience missing, images without a count, idea mining, a series, writing from a scaffold, brainstorming without notes, a LinkedIn tie-break, a virality review, a rewrite from a review |

Maintainer evaluation fixtures live outside the skill in `evaluations/article-crafter/`.

## Example requests

> Adapt `draft.md` for LinkedIn.

> Turn `notes/launch-retro.md` into a Medium article.

> Make X posts from `draft.md`.

> Write a short tweet from `draft.md`.

> Adapt `draft.md` for LinkedIn with 2 images.

> Rate `linkedin_post.md` for virality and shareability.

> Rewrite `linkedin_post.md` using its virality review.

> Mine post ideas from `notes/q3.md` into `ideas/`.

> Help me brainstorm post ideas about onboarding. Put them in `ideas/`.
