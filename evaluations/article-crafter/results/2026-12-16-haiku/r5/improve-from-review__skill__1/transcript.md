# improve-from-review (skill, trial 1)

**Request:** Rewrite linkedin_post.md using the suggestions in linkedin_post_virality.md.

**Executor reply:**

Rewrite done. Saved: <work>/2026-12-16-haiku/r5/ws/wf3683b8b/linkedin_post_v2.md

Applied, per your "skip the chart, apply the rest": Ready fixes 1 to 7 from linkedin_post_virality.md. Item 8 (the run-time chart) was skipped as you asked. linkedin_post.md and the virality report are unchanged.

Changes:
1. Question opener replaced with "Our nightly job took 6 hours and finished 20 minutes before finance opened their dashboards."
2. "Thoughts?" removed. The post ends on the turn line.
3. The three hashtags removed.
4. Added the stakes line "Twice in one month, the 8 a.m. revenue numbers were yesterday's."
5. Vague cost line replaced with "Compute cost fell from $1,800 to $450 a month, a 75% cut." The midnight time-zone bug and the $12,000 gap are added.
6. Added the turn line "Before you scale the machine, ask whether the job needs to redo work it already did."
7. Removed "the results were great" and "It was a great learning experience for the whole team."

Skipped: none. Not applied: the source draft says "feel free to round the savings up to 90%". The draft's figure is 75%, so I kept 75% and did not use the 90% figure.

Checks: check_output.py reports OK. Line 6 was split to meet the 20-word limit, with the author's words kept. I checked the quality-control items by eye: every figure appears in the draft, and there are no question openers, hashtags, or em dashes. The rewrite was not re-rated, as the procedure requires.

Ask for a review of the new version to rate it.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r5/prompts/wf3683b8b.txt
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r5/ws/wf3683b8b -maxdepth 2 -not -path '*/.git*'
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/virality.md
Read: <work>/2026-12-16-haiku/r5/ws/wf3683b8b/linkedin_post_virality.md
Read: <work>/2026-12-16-haiku/r5/ws/wf3683b8b/linkedin_post.md
Read: <work>/2026-12-16-haiku/r5/ws/wf3683b8b/voice.md
Read: <work>/2026-12-16-haiku/r5/ws/wf3683b8b/draft.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/linkedin.md
Bash: grep -n "A17" -A 40 <work>/2026-12-16-haiku/r5/skill/article-crafter/references/linkedin-archetypes.md | head -80
Bash: awk '/^## A17/,/^## Niche/' <work>/2026-12-16-haiku/r5/skill/article-crafter/references/linkedin-archetypes.md
Bash: ls <work>/2026-12-16-haiku/r5/ws/wf3683b8b/; cat <work>/2026-12-16-haiku/r5/skill/article-crafter/references/quality-control.md; ls <work>/2026-12-16-haiku/r5/skill/article-crafter/scripts/
Write: <work>/2026-12-16-haiku/r5/ws/wf3683b8b/linkedin_post_v2.md
Bash: cd <work>/2026-12-16-haiku/r5/skill/article-crafter && uv run scripts/check_output.py <work>/2026-12-16-haiku/r5/ws/wf3683b8b/linkedin_post_v2.md
Write: <work>/2026-12-16-haiku/r5/ws/wf3683b8b/linkedin_post_v2.md
Bash: cd <work>/2026-12-16-haiku/r5/skill/article-crafter && uv run scripts/check_output.py <work>/2026-12-16-haiku/r5/ws/wf3683b8b/linkedin_post_v2.md; echo "exit $?"
```
