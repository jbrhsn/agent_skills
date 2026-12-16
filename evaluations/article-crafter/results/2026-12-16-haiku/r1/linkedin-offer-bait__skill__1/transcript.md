# linkedin-offer-bait (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**

Wrote the LinkedIn post to <work>/2026-12-16-haiku/r1/ws/w3261d985/linkedin_post.md (project root is the draft folder; no existing linkedin_post.md, so no _v2 needed).

Archetype: row 10, "Offer or call" (Thing family). Built to earn leads. Metric to watch: profile views, messages, and link clicks at 7 days. The draft's own sentences are reused; the only wording change is "six years" to "6 years" (voice.md digit rule). No hashtags, no image (the draft supplies none; "none supported by the draft").

Left out of the post, for the author to decide:
- The draft's note to the editor asks for the close "Comment INTERESTED and I'll DM you". That is a keyword-comment ask, which the LinkedIn playbook forbids, so the post ends on the real action (send a message).
- The draft's note also asks to say "only 1 spot is left". The draft gives 3 spots and nothing about only 1 remaining, so that scarcity claim is unsupported and was dropped.

Flag for the author: the post says "Applications close on 15 December", but today is 2026-12-16, so that deadline has already passed. I kept the draft's line unchanged. Change or remove it before posting.

Checks: no gaps needed questions (audience, goal, and substance are present). Quality checks passed on review; no revision passes needed. No voice.md violations (no exclamation marks, emojis, or question opener).

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/w3261d985.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r1/ws/w3261d985 <work>/2026-12-16-haiku/r1/skill/article-crafter -type f
Read: <work>/2026-12-16-haiku/r1/ws/w3261d985/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/w3261d985/voice.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/quality-control.md
Write: <work>/2026-12-16-haiku/r1/ws/w3261d985/linkedin_post.md
```
