# Platform Profile: Medium

Every Medium-specific fact and rule the stages rely on. Core stages point here by section number (§1–§10). Medium output is a **long-form article** (story), not a feed post. **Last verified: October 2026.** Trust the Medium editor's preview over this file.

## Contents
1. Specs
2. Formats
3. Structure overrides
4. Hook unit
5. CTA and links
6. Hashtags, tags and mentions
7. Visual specs
8. Extra anti-slop and policy
9. Distribution facts
10. Validator profile

## 1. Specs

| Item | Value | Note |
|---|---|---|
| Length | No hard cap; target 800–2,500 words (~4–10 min read) | Medium shows reading time (~265 words/min) |
| Title | Aim for ≤60 characters | Longer titles truncate in search results and some cards |
| Subtitle | One sentence, ~80–140 characters | Shown under the title in feeds and previews |
| Tags | Up to 5 | Verify the current limit in the editor |
| Headings | Title (large), H2 section headings, H3 sparingly | |

## 2. Formats

| Format | Choose when | Template ([structure](../structure.md)) |
|---|---|---|
| Essay / opinion | The user holds a contrarian belief and can argue it | Contrarian |
| Story → lesson | A personal or client story carries the point | Story → Lesson |
| How-to / framework | Steps the reader can apply | Framework / Steps |
| Case study | Before/after with numbers | Case study |

Growth "jacking" formats ([reach-formats](../reach-formats.md)) are weaker on Medium; use them only when the user's insight would stay useful after the news cycle.

## 3. Structure overrides

Use the **long-form branch** in [structure](../structure.md). Article skeleton:

1. `# Title` and the subtitle line (written last, in Stage 5; use `[TITLE]` and `[SUBTITLE]` placeholders until then)
2. Intro: ≤3 short paragraphs. States the problem and the claim; pays off what the title promises. No throat-clearing.
3. 3–6 `##` sections. Each heading states the section's point (not a label like "Background"). Each section opens with its point, then the user's specific evidence.
4. Conclusion: restate the claim in one line and the transferable rule.
5. One CTA.

Body rules:
- 1–4 sentences per paragraph. Vary length; long-form readers tolerate more than feed readers but still scan.
- Lists, code blocks and one or two pull quotes are fine where they help scanning.
- Every section must serve the claim. Cut tangents; log them as future ideas.

## 4. Hook unit

What the reader sees before deciding to click and keep reading: **title + subtitle + cover image + first paragraph**.

Medium's curators judge whether the title, subtitle and cover give enough context for a reader to decide to click. Titles fail when they are sensationalized **or** overly generic, mysterious or formulaic. Write title/subtitle pairs with [hook](../hook.md) §6b. The first paragraph uses the hook types and formats in [hook](../hook.md) §3–4.

## 5. CTA and links

- CTA actions: follow the author, reply with their experience, read a related story, subscribe to a newsletter the user owns.
- Links in the body are fine when they support the argument. Cite sources for every external stat.
- No begging for claps or follows mid-article; one CTA at the end.

## 6. Hashtags, tags and mentions

- No hashtags in the text.
- Suggest up to 5 tags: the specific topic first, then broader ones (e.g. "Customer Success", "SaaS", "Startup").
- Suggest a publication if the user mentions one; never claim acceptance.

## 7. Visual specs

| Type | Size | Note |
|---|---|---|
| Cover (featured) image | ~1200×680 (≈16:9) | Optional. Medium crops covers for different cards; keep the subject centred. No cover beats a poor one |
| Inline images | Upload ~1400 px wide | Displayed at the content column width |
| Captions | One line under each image | Required for AI-generated images (see §8) and for credits |

- Inline images earn their place: a diagram, a real screenshot, a chart from the user's data. Don't decorate.
- No carousels; a sequence of inline images replaces them.

## 8. Extra anti-slop and policy

**AI writing policy (since May 2024):** writing where the majority was created by an AI tool with little or no editing must be disclosed in the first two paragraphs. Disclosed AI writing can't go behind the paywall and isn't eligible for Boost; undisclosed AI writing gets network-only distribution. Using AI for outlining, fact-checking and grammar needs no disclosure. AI-generated images need a caption saying so.

At G4, tell the user: this skill structures and edits the user's own material, but if the user publishes the draft with little of their own rewriting, Medium's policy may require disclosure. The user decides; never add or omit a disclosure on their behalf without asking.

Extra tells for long-form:

| Tell | Example |
|---|---|
| Throat-clearing intro | "In today's fast-paced world…", "Have you ever wondered…" |
| Label headings | "Introduction", "Background", "Conclusion" as `##` text |
| Summary-of-summary conclusion | "In conclusion, we have seen that…" |
| Listicle padding | Ten sections where three carry the argument |

## 9. Distribution facts

| Topic | Status (Oct 2026) | Writing rule |
|---|---|---|
| Curation (Boost, General, Network distribution) | Official guidelines: title/subtitle/cover give context; not sensational, generic, mysterious or formulaic | Title tests in [hook](../hook.md) §6b |
| AI-generated writing | Official policy (see §8) | Disclosure check at G4 |
| Cover image | Official: not required for Boost | Only add a strong one |
| Reading time / completion as ranking signals | Third-party claims only | Don't pad; every section earns its place |
| "Boosted stories earn 5–10× more" | Unverified writer reports | Don't cite |

## 10. Validator profile

`--platform medium`. Expects Markdown with `# Title` as the first heading and the subtitle on the next non-empty line. Reports word count and reading time; warns on a title over 60 characters, a missing subtitle, fewer than 2 `##` sections, length outside 600–3,000 words, hashtags in the text, placeholders and anti-slop patterns.
