# scaffold-filled (skill, trial 1)

**Request:** Adapt series/day-12-block-exports-on-row-count-jumps/draft.md for LinkedIn.

**Executor reply:**

Adapted the day-12 draft for LinkedIn.

**Saved:** <work>/2026-12-16-haiku/r5/ws/w97429a99/series/day-12-block-exports-on-row-count-jumps/linkedin_post.md

The post is built only from the draft's "Your draft" text. The series opener "Day 12 of 100 Days of Data and AI:" from series.md leads the hook, and the hook category (Confession, per the A14 formula) differs from Day 10 (Number) and Day 11 (Cost). The checker `scripts/check_output.py` passes after one fix: the paragraph "It has stopped 2 bad files since then. It also blocked..." was split into two paragraphs.

**Platform:** Archetype A14, "Near-miss → what I built" (Story family, row 14), built to earn comments and clicks. The post ends on the draft's own action line, as series.md asks. No question close, no product, no link.

**Gaps:** The draft gives no time span for "2 bad files since then", so the post says "since then" without a period. The "90% of checks useless" figure and the "angle" line sit above the draft heading in the source and were not used.

**Rewrite these yourself:** none. Every sentence is the draft's own, with only the series opener added and one paragraph split.

**Images:** none supported by the draft. If you want one, a simple diagram of the rule (previous run's row count, a 20% band, then block) would fit, flagged for a diagram tool.

**Metric to watch:** comments that answer with a real experience (not one-word replies) at 24 hours.

I did not write image_prompts.md, since the request did not mention images. Final line for the author: "Want AI image prompts for this post? Ask with the number of images."

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r5/prompts/w97429a99.txt
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r5/ws/w97429a99 -maxdepth 4 -not -path '*/.git*' | head -100
Read: <work>/2026-12-16-haiku/r5/ws/w97429a99/series/day-12-block-exports-on-row-count-jumps/draft.md
Read: <work>/2026-12-16-haiku/r5/ws/w97429a99/voice.md
Read: <work>/2026-12-16-haiku/r5/ws/w97429a99/series/series.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r5/ws/w97429a99/series/day-11-name-an-owner-for-every-table/linkedin_post.md
Read: <work>/2026-12-16-haiku/r5/ws/w97429a99/series/day-10-test-every-new-pipeline/linkedin_post.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/quality-control.md
Write: <work>/2026-12-16-haiku/r5/ws/w97429a99/series/day-12-block-exports-on-row-count-jumps/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r5/skill/article-crafter && python3 scripts/check_output.py <work>/2026-12-16-haiku/r5/ws/w97429a99/series/day-12-block-exports-on-row-count-jumps/linkedin_post.md
Edit: <work>/2026-12-16-haiku/r5/ws/w97429a99/series/day-12-block-exports-on-row-count-jumps/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r5/skill/article-crafter && python3 scripts/check_output.py <work>/2026-12-16-haiku/r5/ws/w97429a99/series/day-12-block-exports-on-row-count-jumps/linkedin_post.md; echo "exit=$?"
```
