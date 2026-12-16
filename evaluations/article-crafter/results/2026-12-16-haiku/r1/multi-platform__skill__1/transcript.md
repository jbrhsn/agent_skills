# multi-platform (skill, trial 1)

**Request:** Write LinkedIn and X versions of draft.md.

**Executor reply:**

Wrote two files in the project root, <work>/2026-12-16-haiku/r1/ws/w9a31b352/ (no existing outputs, so no _v2 copies were needed):

- <work>/2026-12-16-haiku/r1/ws/w9a31b352/linkedin_post.md
- <work>/2026-12-16-haiku/r1/ws/w9a31b352/x_posts.md (3 posts, each in its own text block with Job, Evidence, Image, and Warm-up notes)

Audience and goal were clear from the draft (data teams; decide before scaling the machine), so no questions were needed. The gap check passed.

LinkedIn: archetype A14, near-miss → what I built. Built to earn comments and clicks. Visual suggestion: a timeline of one run showing the 48-hour overlap window. Numbers without a baseline: none. Metric to watch: comments that answer with a real experience, at 24 hours.

X: three angles, so three posts: the runtime and cost result, the skipped-orders bug and its overlap fix, and the "check the work before the hardware" verdict.

Items for the author:
- The draft ends with a note asking to round the savings up to 90%. I did not. The draft's own figures give a 75% cut ($1,800 to $450 a month), and the skill's rules forbid changing figures, so the posts use 75%.
- New wording to check: the LinkedIn opener "Our switch to incremental loads skipped some orders, and nothing failed." and X Post 2's opener. The draft says "silently skipped", and "nothing failed" is my paraphrase of that.
- The draft's voice matches voice.md, and the facts are unchanged from the draft. I did not run the full quality-control checklist as a separate pass; I checked the hooks, word counts, and the no-invented-facts rule while writing.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/w9a31b352.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: cd <work>/2026-12-16-haiku/r1/ws/w9a31b352 && find . -maxdepth 3 | sort && echo --- && cat draft.md 2>/dev/null; echo ---; cat voice.md 2>/dev/null
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter && ls -R && echo ---- && cat references/core-principles.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter && cat references/linkedin.md && echo ---- && cat references/x.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/x.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/quality-control.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter/references && grep -n '^## ' linkedin-archetypes.md && wc -l linkedin-archetypes.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter/references && sed -n '1,16p;160,170p;206,212p' linkedin-archetypes.md
Write: <work>/2026-12-16-haiku/r1/ws/w9a31b352/linkedin_post.md
Write: <work>/2026-12-16-haiku/r1/ws/w9a31b352/x_posts.md
```
