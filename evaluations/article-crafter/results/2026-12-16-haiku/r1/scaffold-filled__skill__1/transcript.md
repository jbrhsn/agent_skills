# scaffold-filled (skill, trial 1)

**Request:** Adapt series/day-12-block-exports-on-row-count-jumps/draft.md for LinkedIn.

**Executor reply:**

Wrote the LinkedIn post to <work>/2026-12-16-haiku/r1/ws/w5f6d0f12/series/day-12-block-exports-on-row-count-jumps/linkedin_post.md

Archetype: A14 Near-miss → what I built (family Story, row 14). The draft holds a real failure, a forensic detail (3 days, the customer noticed first), and the check built afterwards. Signal it is built to earn: comments and clicks. Metric to watch: comments that answer with a real experience, at 24 hours.

Hook: Confession formula, prefixed with the series opener "Day 12 of 100 Days of Data and AI:" required by series.md. It is a different category from Day 10 (Number) and Day 11 (Cost), so the series varies its openings.

Deviations from the archetype: the close is the draft's own "add a row-count check ... this week" line, not A14's reader question. series.md requires each post to end on a thing to try this week, and series wins over platform defaults. I added no question.

Other notes:
- Body is the draft's sentences unchanged except digits per voice.md ("one" became "1" in two places).
- No visual suggested: the draft supports no saveable image, so none was proposed.
- Baseline gap: the 20% threshold and "2 bad files since then" have no stated run count, so the frequency of the check firing is unknown.
- Quality checks run by hand against quality-control.md; no failures found.
- Not written: image_prompts.md (images were not requested), and nothing was written outside the draft folder.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/w5f6d0f12.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r1/ws/w5f6d0f12 -maxdepth 4 | head -200
Read: <work>/2026-12-16-haiku/r1/ws/w5f6d0f12/series/day-12-block-exports-on-row-count-jumps/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/w5f6d0f12/voice.md
Read: <work>/2026-12-16-haiku/r1/ws/w5f6d0f12/series/series.md
Read: <work>/2026-12-16-haiku/r1/ws/w5f6d0f12/series/day-11-name-an-owner-for-every-table/linkedin_post.md
Read: <work>/2026-12-16-haiku/r1/ws/w5f6d0f12/series/day-10-test-every-new-pipeline/linkedin_post.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter/references && grep -n "^## " linkedin-archetypes.md | head -60
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/quality-control.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter/references && sed -n 160,171p linkedin-archetypes.md
Write: <work>/2026-12-16-haiku/r1/ws/w5f6d0f12/series/day-12-block-exports-on-row-count-jumps/linkedin_post.md
```
