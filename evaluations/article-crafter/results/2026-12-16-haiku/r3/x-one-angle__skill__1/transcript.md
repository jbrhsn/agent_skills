# x-one-angle (skill, trial 1)

**Request:** Make X posts from draft.md.

**Executor reply:**

Wrote the X posts for the draft, using the recommended audience and goal the coordinator confirmed.

Saved: <work>/2026-12-16-haiku/r3/ws/w22a553f7/x_posts.md

Audience and goal used: data platform leads who run a shared warehouse where tables have no named owner. Goal: they should think that a named owner, not a new tool, is what gets data-quality tickets fixed.

Platform: 2 posts. The draft has one change and one figure, so the skill's rule gives exactly 2 posts.
1. Ownership over tooling (share): "Our data-quality fix was an owner column."
2. The fix-time result (follow): the median time to fix a data-quality ticket went from 11 days to 2 after one change.

Gaps: the draft has no screenshot or chart, so the notes ask the author for their own catalog screenshot or ticket-data chart. The draft's last section suggests saying the fix time "dropped 90%". That figure is not in the draft (its figures are 11 days to 2), so I did not use it.

Failed checks: none. scripts/check_output.py (run with uv run) reported OK for x_posts.md.

Images: not requested, so no image_prompts.md was written.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r3/prompts/w22a553f7.txt
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/SKILL.md
Bash: cd <work>/2026-12-16-haiku/r3/ws/w22a553f7 && find . -maxdepth 3 | sort && echo --- && ls -la <work>/2026-12-16-haiku/r3/skill/article-crafter
Read: <work>/2026-12-16-haiku/r3/ws/w22a553f7/draft.md
Read: <work>/2026-12-16-haiku/r3/ws/w22a553f7/voice.md
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/references/x.md
Bash: cd <work>/2026-12-16-haiku/r3/skill/article-crafter/references && grep -n "^## " core-principles.md && awk '/^## .*[Gg]ap check/,/^## [^G]/' core-principles.md | head -80
Bash: cd <work>/2026-12-16-haiku/r3/skill/article-crafter/references && sed -n 1,17p core-principles.md && sed -n 35,50p core-principles.md && sed -n 93,103p core-principles.md
Bash: cd <work>/2026-12-16-haiku/r3/skill/article-crafter && ls scripts references && cat references/quality-control.md | head -120
Write: <work>/2026-12-16-haiku/r3/ws/w22a553f7/x_posts.md
Bash: cd <work>/2026-12-16-haiku/r3/skill/article-crafter && (uv run scripts/check_output.py <work>/2026-12-16-haiku/r3/ws/w22a553f7/x_posts.md 2>&1 || python3 scripts/check_output.py <work>/2026-12-16-haiku/r3/ws/w22a553f7/x_posts.md 2>&1)
```
