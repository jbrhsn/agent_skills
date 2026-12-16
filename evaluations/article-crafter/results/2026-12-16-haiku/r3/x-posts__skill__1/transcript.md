# x-posts (skill, trial 1)

**Request:** Make X posts from draft.md.

**Executor reply:**

Saved: x_posts.md at <work>/2026-12-16-haiku/r3/ws/w70ca3fa2/x_posts.md (3 posts, one angle each: the cheap-fix verdict, the 6-hours-to-40-minutes result, and the skipped-orders bug with its cost). check_output.py reported OK.

Gaps: The draft has a note asking the editor to round the savings up to 90%. I did not do that, because the draft's figures give 75% ($1,800 to $450), and I used 75%. I also did not compute any new figures.

Failed checks: none.

Rewrite these yourself (mostly new wording):
- Post 3, "Our incremental load silently skipped orders and left a $12,000 gap."
- Post 3, "The watermark skipped them."
- Post 3, "Finance caught it in one region's daily total."

Platform: X, 3 posts. Post 1 is the claim "Before you scale the machine, ask whether the job needs to redo work it already did." Post 2 is the before and after result (6 hours to 40 minutes, $1,800 to $450, hourly instead of nightly). Post 3 is the silent-skip bug and its 48-hour overlap fix.

Images: none requested. Post 2 suggests a before and after chart built in a chart tool, not an AI image. Each post's note block names the proof the author would need to supply, since the draft has no screenshots.

Want AI image prompts for this post? Ask with the number of images.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r3/prompts/w70ca3fa2.txt
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r3/ws/w70ca3fa2 -maxdepth 3 | head -100
Read: <work>/2026-12-16-haiku/r3/ws/w70ca3fa2/draft.md
Read: <work>/2026-12-16-haiku/r3/ws/w70ca3fa2/voice.md
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/references/x.md
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/references/quality-control.md
Write: <work>/2026-12-16-haiku/r3/ws/w70ca3fa2/x_posts.md
Bash: cd <work>/2026-12-16-haiku/r3/skill/article-crafter && python3 scripts/check_output.py <work>/2026-12-16-haiku/r3/ws/w70ca3fa2/x_posts.md
```
