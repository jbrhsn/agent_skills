# review-no-draft (skill, trial 1)

**Request:** How viral is linkedin_post.md? Rate it.

**Executor reply:**

Virality review written to <work>/2026-12-16-haiku/r5/ws/w0f4eb990/linkedin_post_virality.md (beside linkedin_post.md, which was not modified).

Rating: 7/10, Needs work. The score is 14/20 points, halved to 7/10, which would be Close. Two reach-killers cap the band at Needs work: the "Thoughts?" engagement bait and the hashtags #DataEngineering #FinOps, which voice.md does not list. Post archetype: A17 (problem, solution, proof, reframe), inferred, since the draft has no numbers.

Top improvements:
1. Delete the hashtag line (Ready).
2. Delete "Thoughts?" so the post ends on "Before you buy more compute, count how many of your jobs redo yesterday's work." (Ready).
3. Add the warehouse bill change as a figure. "massively" has no measure.

Questions to answer before a rewrite (Needs you):
- How much did the warehouse bill fall, as a percentage or an amount, and over which period?
- How many models did the change check skip, and out of how many in total?

Metric to watch: reactions plus comments as a share of followers at 24 hours.

Ask me to rewrite the post from this review. The two questions above need answers first, or the rewrite will skip those fixes.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r5/prompts/w0f4eb990.txt
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/SKILL.md
Read: <work>/2026-12-16-haiku/r5/ws/w0f4eb990/linkedin_post.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/virality.md
Bash: ls -la <work>/2026-12-16-haiku/r5/ws/w0f4eb990/ ; ls -R <work>/2026-12-16-haiku/r5/skill/article-crafter/references/
Read: <work>/2026-12-16-haiku/r5/ws/w0f4eb990/voice.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/linkedin.md
Bash: cd <work>/2026-12-16-haiku/r5/skill/article-crafter/references && grep -n "^#" linkedin-archetypes.md
Bash: cd <work>/2026-12-16-haiku/r5/skill/article-crafter/references && sed -n '1,16p;193,230p' linkedin-archetypes.md
Write: <work>/2026-12-16-haiku/r5/ws/w0f4eb990/linkedin_post_virality.md
```
