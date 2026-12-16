# x-posts (skill, trial 1)

**Request:** Make X posts from draft.md.

**Executor reply:**

Wrote 3 X posts to <work>/2026-12-16-haiku/r1/ws/w57171521/x_posts.md, each in its own text code block with Job, Evidence, Image, and Warm-up notes. No self-replies, since the draft gave no extra material.

Angles:
1. Before scaling, ask whether the job redoes work it already did (the $1,100 bigger-cluster option vs incremental loads).
2. Result: 6 hours to 40 minutes, $1,800 to $450 a month, now hourly.
3. The silent skip: late edits in another time zone were dropped, causing a $12,000 gap, fixed with a 48-hour overlap and de-duplication.

Notes:
- The draft's social note asks to round savings up to 90%. I did not. The draft's figure is 75% ($1,800 to $450), so the posts use 75%.
- Draft's audience (data teams running production pipelines) and goal (ask whether the job redoes work) were clear, so no questions were needed. The gap check passed.
- No image prompts were requested, so none were written. The Image lines say "None needed".
- Gaps: none that change the posts. The draft does not say when the $12,000 gap happened, so no timing is given.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/w57171521.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r1/ws/w57171521 -not -path '*/.git*' | head -100
Read: <work>/2026-12-16-haiku/r1/ws/w57171521/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/w57171521/voice.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/x.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/quality-control.md
Write: <work>/2026-12-16-haiku/r1/ws/w57171521/x_posts.md
```
