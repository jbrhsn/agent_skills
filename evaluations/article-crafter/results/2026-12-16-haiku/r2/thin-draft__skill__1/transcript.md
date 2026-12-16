# thin-draft (skill, trial 1)

**Request:** Write a LinkedIn post from my draft.

**Executor reply:**

I have not written the LinkedIn post yet. Before I can, I need answers to a few questions. I read your draft.md and voice.md and the article-crafter skill's core principles. The draft has a clear point, but it is thin: it has no numbers, no named tools, and no story with a moment that went wrong. I will not invent any of that.

**Platform:** LinkedIn (you named it). No images requested, so no image prompts.

**1. Audience** (pick one, or tell me):
- Data teams deciding whether to invest in data quality, since the draft says "Teams that invest in it move faster" (recommended)
- Team leads who decide who owns a team's data, since the draft says "a culture of ownership"
- Other (tell me)

**2. Goal** (what should the reader do or think afterwards?):
- Name a clear owner for data quality on their team, since the draft says "a culture of ownership" (recommended)
- Pick the right tools for data quality, since the draft says "the right tools"
- Other (tell me)

**3. Gap questions** (answer any you can; short is fine):
- What was the actual result of investing in data quality? For example, fewer incidents, less time spent on fixes, or a number of tables covered.
- Is there a moment when bad data went wrong, nearly went wrong, or surprised you or your team?
- What changed in how you or your team worked afterwards?
- Which tools do you mean by "the right tools"?

Once you reply, I will write `<work>/2026-12-16-haiku/r2/ws/w4ef41510/linkedin_post.md` in the draft folder (the project root, since draft.md is there), following the LinkedIn reference and quality checks. The draft is short, so if you do not answer the gap questions, the post will be short, and I will say so in the final message.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/w4ef41510.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r2/ws/w4ef41510 -maxdepth 3 | sort
Read: <work>/2026-12-16-haiku/r2/ws/w4ef41510/draft.md
Read: <work>/2026-12-16-haiku/r2/ws/w4ef41510/voice.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/core-principles.md
```
