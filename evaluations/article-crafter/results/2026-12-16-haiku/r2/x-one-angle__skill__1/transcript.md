# x-one-angle (skill, trial 1)

**Request:** Make X posts from draft.md.

**Executor reply:**

Saved: <work>/2026-12-16-haiku/r2/ws/w81f4378a/x_posts.md

Per the coordinator's instruction, I used the recommended option for both questions: audience is data engineers or platform teams who own warehouse tables, and goal is assigning a named owner to each table.

Platform: X, 3 posts, each with a different angle:
1. The fix-time result (share): median data-quality fix time went from 11 days to 2.
2. The platform team that felt no responsibility (reply): an arguable claim about who owns data quality.
3. One owner column, shown in the catalog (follow): the change the author's team made.

Gaps:
- The draft's closing note suggests saying the fix time dropped 90%. The draft states only 11 days to 2, so I did not compute or use a percentage.
- Post 3's closer, "Until March, most of our tables had no name on them," is an inference from the draft (the owner column was added in March and most tables belonged to the platform). The author should confirm it.
- Post 1's second line, "before we changed anything," and Post 2's "so their tickets sat for weeks," are light paraphrases of the draft's "Nulls sat in tickets for weeks." The author should confirm both.
- The draft has no screenshot or quoted source. Notes say so, and suggest an optional chart of 11 and 2 days if the author has the ticket data.

Failed checks: I did not run the X pre-save checklist as a separate pass. By hand, all three hooks are 12 words or fewer, none is a question, there are no hashtags or emoji, and each post is plain text. No self-replies were written because the draft supplies no link or extra material.

Images: not requested, so no image_prompts.md.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/w81f4378a.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r2/ws/w81f4378a -maxdepth 3 | sort
Read: <work>/2026-12-16-haiku/r2/ws/w81f4378a/draft.md
Read: <work>/2026-12-16-haiku/r2/ws/w81f4378a/voice.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/x.md
Write: <work>/2026-12-16-haiku/r2/ws/w81f4378a/x_posts.md
```
