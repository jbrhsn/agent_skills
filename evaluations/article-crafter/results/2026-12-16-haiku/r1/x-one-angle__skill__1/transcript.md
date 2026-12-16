# x-one-angle (skill, trial 1)

**Request:** Make X posts from draft.md.

**Executor reply:**

Wrote the X posts, using the recommended options you were sent: audience is data platform teams who own a shared warehouse and get data-quality tickets, and the goal is to think that data quality is an ownership problem, not a tooling problem.

Output: <work>/2026-12-16-haiku/r1/ws/wcc33da67/x_posts.md

It holds 2 posts, because the draft supports only two angles:
1. The result: median fix time for data-quality tickets went from 11 days to 2, with the owner column and "We did not buy a tool."
2. The ownership mechanism: nulls sat in tickets for weeks, and a table with a named owner gets its tickets answered by a person.

Each post has its job and notes beneath its code block.

Notes for the final message:
- The draft's last line asks for "90%". That is a note to the editor, not post text, and 11 to 2 days is about an 82% drop. I used the exact figures and did not write 90%.
- Unsupported claims: none. Every number and statement comes from the draft.
- Quality checks: no failures that I could confirm. Post 1's hook is a result with both end states and figures. Post 2's hook is a cost. Their structures and closers differ.
- Images were not requested. Want AI image prompts for this post? Ask with the number of images.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/wcc33da67.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: ls -la <work>/2026-12-16-haiku/r1/ws/wcc33da67
Read: <work>/2026-12-16-haiku/r1/ws/wcc33da67/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/wcc33da67/voice.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/x.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/quality-control.md
Write: <work>/2026-12-16-haiku/r1/ws/wcc33da67/x_posts.md
```
