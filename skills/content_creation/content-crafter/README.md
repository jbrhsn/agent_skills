# content-crafter

<p align="center">
  <img src="../../../assets/readme/hero-content-crafter.svg" alt="One draft, four platforms: LinkedIn, Medium, X and YouTube" width="100%">
</p>

Turns your draft, or just a topic and your answers to a few questions, into a LinkedIn post, a Medium article, a set of X posts, or a YouTube video package (script, visual direction, SEO) in your own voice, written next to the draft. It also rates a finished post's virality and rewrites it from that review, and mines rough notes into post ideas before you have a draft.

The skill's stance: the piece stays yours. It keeps your sentences where they work, rewrites only what fails a named rule, and never invents a fact, number, quote, or story. When there is nothing of you in the source, or the draft is thin, it asks you instead of filling the gap.

## Author interview

A piece written from a topic alone says what everyone else has said. So before writing, the skill looks for two things in your source: an experience of yours and an opinion of yours. If both are missing, it asks about 5 quick questions and 2-3 open ones in one message. If one is missing, it asks only for that. If both are there, it doesn't ask.

Your answers go at the end of your draft, word for word, and the piece is written from that file. Corrected facts and sourced research can be added there too, each under its own heading. Nothing you wrote is changed. With only a topic, it creates `draft.md` for you. You can skip any question; skip them all and a draft still gives a shorter, more general post, but a topic alone gives none.

## Storytelling

<p align="center">
  <img src="../../../assets/readme/diagram-story.svg" alt="The story check picks Spine, Touch or None" width="100%">
</p>

Every piece gets a story check. **Spine** means a change is the point, so the whole piece is told as a story. **Touch** means one real moment opens or proves an informational piece. **None** means a story would only delay the reader, as in a checklist. The final message says which it used; ask for more or less.

For Spine and Touch it uses `references/storytelling.md`: slow down for one moment, show it through a detail, keep a question open, and return to the opening at the end. If your draft has the event but not the moment, it asks what you saw or did. It never makes up a scene, a quote, or a feeling. Image prompts, thumbnails, visuals, mining questions, and virality fixes use the same idea.

## How it works

<p align="center">
  <img src="../../../assets/readme/diagram-content.svg" alt="Read the draft, ask what is missing, write for the platform, check and save" width="100%">
</p>

These steps are for posts. YouTube has its own flow, below.

1. Reads the source draft (the file you name, else `draft.md` in the content home: `content-creation/` when your project has that folder, else the project root). It never changes what you wrote; it only adds your answers, corrections, and sourced research at the end.
2. Reads `voice.md` from the content home. If it is missing it copies the template there and asks you to fill it in.
3. Makes sure it knows the reader and what they should do afterwards, offering suggestions built from your draft if not.
4. Interviews you if the source has no experience or opinion of yours (see above). Otherwise it runs a gap check and asks up to 5 short questions if the draft lacks a clear point, concrete specifics, or a real story with some conflict. All questions go out in one message.
5. Loads only the target platform's reference, writes the piece, runs the quality checks, and saves it. For LinkedIn and X, a small script also checks line and hook length.
6. If you asked for images, writes `image_prompts.md` from the finished post.

Everything it writes goes in the draft's folder; an existing file is never overwritten (`_v2`, `_v3` copies instead). `voice.md` always lives in the content home. Caveats, gaps, and the paragraphs worth rewriting in your own words come in the chat message, not the file.

## Platforms

- **LinkedIn** (`linkedin_post.md`, feed posts only): the skill picks one of seventeen archetypes your draft can fill, which sets the skeleton, close, and the signal the post is built to earn (reactions, comments, saves, reposts, or leads). No hashtags unless `voice.md` lists them.
- **Medium** (`medium_article.md` plus `medium_notes.md`): one of twelve archetypes sets the shape and headline. The notes file is your publishing guide: which publication to submit to, paywall, SEO settings, tags, and a pre-submit checklist.
- **X** (`x_posts.md`): 2-5 posts by default, one per distinct angle in your draft, each in a code block for clean copying, with a note on evidence to attach and a warm-up step. Ask explicitly for a single post, a 280-character post, a long post, or an X article. No threads.

The platform rules come from November 2026 teardowns of top posts and publication guidelines, kept in `references/`.

The research covers the three post platforms.

**Tracking LinkedIn posts.** Note the goal and archetype before posting, then at 24 hours and 7 days record impressions, reactions, comments, reposts, saves, profile views, follower change, and messages. Engagement ratio is (reactions + comments) ÷ followers; in the small-account sample, 5% was good and 15% a breakout. Every 10 posts, keep the top 3 archetype and hook combinations and drop the bottom 3. Judge offers and showcases by messages and profile views, not comments.

## YouTube videos

Ask for a video from a draft, notes, a finished post, or just an idea. If the source has nothing of you in it, the interview comes first. Then it sends one setup message (video type, viewer and promise, three directions with a title and first line), you pick or change anything, and it writes:

- `youtube_script.md`: only the spoken words, so you can paste it into a voice generator or read it from a teleprompter.
- `youtube_visuals.md`: what is on screen for every line, and where: talking head, screen recording, diagrams, text overlays, sound. Faceless videos get no talking head. It also holds demo code and pronunciation notes.
- `youtube_seo.md`: five titles rated out of 10, thumbnail concepts, a description with chapters, tags, and upload settings. The ratings compare titles; they don't predict views.

You drive. The craft advice is all defaults: if you want a greeting, a question hook, or a title it rated low, it uses yours and mentions any cost once. It only won't make up your results or stories; it asks for them. Say "just write it" to skip the setup message. YouTube's limits in the references were checked in December 2026.

## Virality review

Ask "How shareable is `linkedin_post.md`?" and it writes `linkedin_post_virality.md` beside the post: 10 components rated against the platform's research, a score out of 10 with a band, and up to 8 improvements. Each improvement is marked **Ready** (uses only your words and numbers) or **Needs you** (asks for a fact rather than inventing it). It measures what the post has, not a forecast of views. "Rewrite the post from the review" applies the fixes and saves the next `_v` copy; "make it more viral" does both in one go.

## Idea mining

Point it at rough notes and a target folder, and it creates one folder per idea, each with a short `draft.md` scaffold: the idea, its angle, who it is for, a quote from your notes, and questions about what to add. Write the draft under `## Your draft`, or let the interview fill it, then ask for a platform. With no notes, it asks you 5-8 questions about your own experience, saves the answers to `brainstorm.md`, and mines those. If the folder holds your `series.md`, ideas and later posts follow it.

## Voice profile and AI detection

`voice.md` belongs to your project, not the skill, so syncs never overwrite it. The skill ships only the blank template.

The skill avoids phrasing readers recognise as AI, but uses no evasion tricks: they don't fool current detectors and can flag genuine text. No method guarantees a detector pass. What protects you: write the draft yourself in a tool with version history, rewrite flagged sections by hand rather than through a humanizer, check full-length text with the tool your client uses, fact-check before publishing, and agree in writing what AI help is allowed.

## Files

| File | Purpose |
|---|---|
| `SKILL.md` | Agent-facing outcome, firm rules, and workflow |
| `references/core-principles.md` | Shared writing principles and the gap check |
| `references/linkedin.md`, `linkedin-archetypes.md`, `medium.md`, `medium-publishing.md`, `x.md` | Platform research, loaded one platform at a time |
| `references/youtube.md`, `youtube-production.md` | The video flow and script craft; visuals and SEO |
| `references/author-interview.md` | Interview questions, and the rules for adding to a draft |
| `references/storytelling.md` | Story craft for every format, loaded when the story check calls for it |
| `references/quality-control.md` | Checks run before saving a post |
| `references/images.md`, `virality.md`, `idea-mining.md`, `idea-prompts.md` | Loaded only for images, review, or mining |
| `references/examples.md` | Nineteen worked runs |
| `assets/` | Templates for `voice.md` and idea scaffolds |
| `scripts/check_output.py` | Line, paragraph, hook, and X post lengths; script runtime and start times; visuals coverage; chapter rules |

## Example requests

> Adapt `draft.md` for LinkedIn with 2 images.

> Turn `notes/launch-retro.md` into a Medium article.

> Make X posts from `draft.md`.

> Write a LinkedIn post about running a book club at work.

> Turn `draft.md` into a faceless YouTube video.

> Write a 40-second Short from `medium_article.md`.

> Make `linkedin_post.md` read more like a story.

> Rate `linkedin_post.md` for virality, then rewrite it from the review.

> Mine post ideas from `notes/q3.md` into `ideas/`.

> Help me brainstorm post ideas about onboarding. Put them in `ideas/`.
