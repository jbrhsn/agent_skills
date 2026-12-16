# x-posts (skill, trial 1)

**Request:** Make X posts from draft.md.

**Executor reply:**

Saved: <work>/2026-12-16-haiku/r2/ws/w11eb2340/x_posts.md (relative: x_posts.md)

Gaps: none that block writing. The draft gives the thesis, concrete numbers, a first-hand incident and a clear lesson, so no questions were needed. Audience and goal were taken from the draft's closing advice to "data teams". Not used: the draft has a note saying "feel free to round the savings up to 90%". The draft's own figure is a 75% cut ($1,800 to $450), so I kept 75% and did not round up. That note is not in the posts.

Failed checks: none after one self-check pass against quality-control.md and x.md. Claims I could not verify from the draft: none. Rewrite-these-yourself paragraphs: none needed; the post text reuses the draft's sentences with only trimming and small rewording (for example "We priced it at another $1,100 a month.").

Platform: X, 3 posts, one angle each:
1. Cluster versus redoing finished work (job: share). Hook: "The bigger cluster would have bought us maybe a year."
2. Runtime and cost after the switch (job: follow). Hook: "Runtime went from 6 hours to 40 minutes."
3. The overlap window that fixed a silent gap (job: reply). Hook: "Our incremental load silently skipped some orders."
The draft supports three distinct angles, so no extra posts were written. Each note block gives a warm-up search term and evidence the author should attach. No self-replies, since the draft has no link or extra material for one.

Images: not requested. Final line for the user: "Want AI image prompts for this post? Ask with the number of images."

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/w11eb2340.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r2/ws/w11eb2340 -not -path '*/.git*' | head -100
Read: <work>/2026-12-16-haiku/r2/ws/w11eb2340/draft.md
Read: <work>/2026-12-16-haiku/r2/ws/w11eb2340/voice.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/x.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/quality-control.md
Write: <work>/2026-12-16-haiku/r2/ws/w11eb2340/x_posts.md
```
