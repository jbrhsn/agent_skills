# multi-platform (skill, trial 2)

**Request:** Write LinkedIn and X versions of draft.md.

**Executor reply:**

Wrote LinkedIn and X versions of draft.md in the project root <work>/2026-12-16-haiku/r2/ws/wddd7263b, following the article-crafter SKILL.md from the skill folder given in the prompt.

**Saved:**
- <work>/2026-12-16-haiku/r2/ws/wddd7263b/linkedin_post.md
- <work>/2026-12-16-haiku/r2/ws/wddd7263b/x_posts.md

**Gaps:** None material. The draft's facts, numbers, and first-hand story are all used as written. The draft contains a line addressed to whoever edits it for social ("feel free to round the savings up to 90%"). I did not follow it: the draft's own figure is a 75% cut ($1,800 to $450), and that figure stays. That line is also not part of the post and should be removed from the draft if it is not meant for the author.

**Failed checks:** None. The LinkedIn checker (`scripts/check_output.py`) passed after three lines were split.

**Rewrite these yourself:** Not needed. Nearly all the wording is the draft's own sentences. The hook and the line before the "Instead" paragraph are the only places I recomposed text.

**Platform:**
- LinkedIn: archetype A14, Near-miss → what I built (family: Story). It is built to earn comments. Metric to watch: comments that answer with a real experience, at 24 hours. Visual suggestion: a before/after bar chart of runtime (6 hours vs 40 minutes) and monthly cost ($1,800 vs $450), built in a chart tool. No baseline is missing.
- X: 3 posts, each with its own angle:
  1. The lesson: ask whether the job redoes work it already did (job: share).
  2. The silent skip and the 48-hour overlap window fix (job: save).
  3. The runtime and cost results (job: share).
  Each post has its own note block (job, evidence, image, warm-up search term).

**Images:** Not requested. Want AI image prompts for this post? Ask with the number of images.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/wddd7263b.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r2/ws/wddd7263b <work>/2026-12-16-haiku/r2/skill/article-crafter -type f
Read: <work>/2026-12-16-haiku/r2/ws/wddd7263b/voice.md
Read: <work>/2026-12-16-haiku/r2/ws/wddd7263b/draft.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/x.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/quality-control.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter/references && grep -n "^## " linkedin-archetypes.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter/references && sed -n '1,16p;160,170p;206,230p' linkedin-archetypes.md
Write: <work>/2026-12-16-haiku/r2/ws/wddd7263b/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && python3 scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/wddd7263b/linkedin_post.md
Edit: <work>/2026-12-16-haiku/r2/ws/wddd7263b/linkedin_post.md
Edit: <work>/2026-12-16-haiku/r2/ws/wddd7263b/linkedin_post.md
Edit: <work>/2026-12-16-haiku/r2/ws/wddd7263b/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && python3 scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/wddd7263b/linkedin_post.md && echo PASS
Write: <work>/2026-12-16-haiku/r2/ws/wddd7263b/x_posts.md
```
