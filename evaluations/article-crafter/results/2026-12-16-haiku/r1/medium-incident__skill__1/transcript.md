# medium-incident (skill, trial 1)

**Request:** Turn draft.md into a Medium article.

**Executor reply:**

Wrote a Medium article from draft.md, plus its publishing notes, in the project root <work>/2026-12-16-haiku/r1/ws/wec39df60/:

- <work>/2026-12-16-haiku/r1/ws/wec39df60/medium_article.md (244 words, about 1 min read)
- <work>/2026-12-16-haiku/r1/ws/wec39df60/medium_notes.md

How it was built:
- Archetype 2 (incident explainer) with the Moment game, since the draft is a dated incident with known and unknown parts and ends on one next step. The article keeps the draft's sentences almost unchanged. Only the subtitle and two subheads are new wording.
- Headline is the draft's own title. Subtitle: "An upgrade without initialize let an attacker drain the fee vault." Subheads: "Same transaction does not make initialize safe" (the draft's limit sentence) and "Check your last upgrade script" (the draft's closing advice).
- Audience and goal were taken from the draft's closing line (smart-contract developers, check their last upgrade script). No gap questions were needed.

Notes summary:
- First choice is self-publishing, because the Moment game routes there. Fallback is Level Up Coding for a later follow-up. Level Up Coding asks that stories not be removed after publishing.
- Paywall is the default (member-only).
- Story settings: SEO title "Smart Contract Upgrade Exploit Explained", slug, a 147-character SEO description, five tags, kicker INCIDENT.

Points for the author to decide:
- The incident is dated 3 November 2026, about six weeks before today, so the news peg is already older than the Moment game assumes. Publish soon or reconsider the game.
- The first paragraph's parenthetical ("a made-up name for this write-up, the project asked not to be named") is kept as written. Decide whether it belongs in published text.
- 410,000 dollars and 17 minutes have no baseline in the draft.
- The profile bio needs years of experience, which voice.md does not give.

I did not modify draft.md or voice.md. No images were requested, so no image_prompts.md was written.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/wec39df60.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: ls -la <work>/2026-12-16-haiku/r1/ws/wec39df60 && find <work>/2026-12-16-haiku/r1/ws/wec39df60 -type f | head -100
Read: <work>/2026-12-16-haiku/r1/ws/wec39df60/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/wec39df60/voice.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter && ls -R && wc -l references/*.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/medium.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/quality-control.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/medium-publishing.md
Write: <work>/2026-12-16-haiku/r1/ws/wec39df60/medium_article.md
Bash: cd <work>/2026-12-16-haiku/r1/ws/wec39df60 && wc -w medium_article.md && printf '%s' "A bridge upgrade shipped without its initialize call let an attacker take the fee vault in 17 minutes. Here is what to check in your deploy script." | wc -m
Write: <work>/2026-12-16-haiku/r1/ws/wec39df60/medium_notes.md
```
