# review-no-draft (skill, trial 1)

**Request:** How viral is linkedin_post.md? Rate it.

**Executor reply:**

Virality review written: <work>/2026-12-16-haiku/r1/ws/wd0d867cd/linkedin_post_virality.md

Rating: 4.5/10, Needs work (9/20 points). Reach-killers: "Thoughts?" (engagement bait), the hashtags "#DataEngineering #FinOps" (voice.md lists none), and the unqualified hype claim "We cut our warehouse bill massively". The post's post-level archetype was inferred as A17 (Problem, solution, proof, reframe), with no audience or goal stated in the post, so "Built for" is marked inferred. No draft.md exists in the project folder, so the post was the only fact source.

Top improvements:
1. Remove "Thoughts?" (reach-killer, Ready).
2. Remove the hashtag line (reach-killer, Ready).
3. Replace the hype claim with a figure (Needs you).

Questions for you (Needs you):
- How much did the warehouse bill fall, as a dollar amount or percentage, and over which period?
- How many models does the change check cover, and how many skipped on a typical day?
- What did the bill cost before and after the change, and did the check miss any change or cause any problem?
- What was the warehouse bill for the quarter before and after the change? (same figures as the first question, needed for the before-and-after shape of A17)

Ask me to rewrite the post from this review.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/wd0d867cd.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/virality.md
Read: <work>/2026-12-16-haiku/r1/ws/wd0d867cd/linkedin_post.md
Read: <work>/2026-12-16-haiku/r1/ws/wd0d867cd/voice.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r1/ws/wd0d867cd
Bash: ls -la <work>/2026-12-16-haiku/r1/ws/wd0d867cd/ && grep -n "^## " <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin-archetypes.md
Write: <work>/2026-12-16-haiku/r1/ws/wd0d867cd/linkedin_post_virality.md
Edit: <work>/2026-12-16-haiku/r1/ws/wd0d867cd/linkedin_post_virality.md
```
