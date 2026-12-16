# review-linkedin-weak (skill, trial 1)

**Request:** Rate linkedin_post.md for virality and shareability.

**Executor reply:**

Virality review written: <work>/2026-12-16-haiku/r1/ws/wfc1f39b8/linkedin_post_virality.md (beside linkedin_post.md; the post, draft.md and voice.md are unchanged).

Rating: 2/10, Not ready (points 4.5/20, halved and rounded down). Built for: Mixed (A17, problem, solution, proof, reframe), inferred from the post.

Reach-killers: the first line is a question ("Have you ever thought about whether your data pipeline is doing too much work?"), "Thoughts?" is engagement bait, and the three hashtags are not listed in voice.md.

Top 3 improvements (all Ready, from the draft's own words):
1. Replace the question hook with "For three years our nightly job rebuilt every sales table from scratch."
2. Cut "Thoughts?" and the hashtags.
3. Add the draft's near-miss and limit: the time-zone orders silently skipped, the $12,000 gap, the 48-hour overlap window, and its 4-minute cost.

Note: the draft contains a line saying "feel free to round the savings up to 90%". I did not use it. The draft's own figures ($1,800 to $450 a month) give a 75% cut, and the suggested fix uses 75%.

Ask me to rewrite the post from this review.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/wfc1f39b8.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: ls -la <work>/2026-12-16-haiku/r1/ws/wfc1f39b8 && find <work>/2026-12-16-haiku/r1/skill/article-crafter -type f
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/virality.md
Read: <work>/2026-12-16-haiku/r1/ws/wfc1f39b8/linkedin_post.md
Read: <work>/2026-12-16-haiku/r1/ws/wfc1f39b8/voice.md
Read: <work>/2026-12-16-haiku/r1/ws/wfc1f39b8/draft.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Bash: grep -n "^## \|^### " <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin-archetypes.md
Write: <work>/2026-12-16-haiku/r1/ws/wfc1f39b8/linkedin_post_virality.md
```
