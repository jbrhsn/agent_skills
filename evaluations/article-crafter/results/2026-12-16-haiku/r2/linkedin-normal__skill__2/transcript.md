# linkedin-normal (skill, trial 2)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**

Saved: linkedin_post.md (in the project root, <work>/2026-12-16-haiku/r2/ws/w59452288/linkedin_post.md). The draft and voice.md were read in full; voice.md is filled in. The draft has no "## Your draft" heading, so it is an ordinary draft.

Gaps:
- The draft's note to "round the savings up to 90%" was not applied. The post keeps the draft's 75% figure (from $1,800 to $450 a month).
- "In week two" is the draft's own wording and does not say week two of what. The post keeps it as written.
- Audience is "other data teams" (from the draft) and the voice's pipeline engineers. Goal is the draft's closing advice: check whether the job redoes finished work before scaling.

Failed checks: none. check_output.py reports OK. The quality-control gates and checks 4-14 pass.

Rewrite these yourself: none. The post keeps the draft's sentences and only splits long ones at commas. The hook pairs the draft's cost line with its forensic detail.

Platform:
- Archetype: A14 Near-miss → what I built (Story family, row 14). Built to earn comments and clicks.
- No "Final message" caveat applies to A14.
- Visual the draft supports: a before/after bar pair for runtime (6 hours to 40 minutes) and cost ($1,800 to $450 a month), or a diagram of the 48-hour overlap window re-read on each run.
- Metric to watch: comments that answer with a real experience, at 24 hours.

Images: not requested. Want AI image prompts for this post? Ask with the number of images.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/w59452288.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Bash: cd <work>/2026-12-16-haiku/r2/ws/w59452288 && find . -maxdepth 3 | sort && echo --- && cat draft.md 2>/dev/null; echo ---; cat voice.md 2>/dev/null
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && ls -R . && echo --- && cat references/core-principles.md && echo ---- && cat references/linkedin.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/linkedin.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && grep -n '^## ' references/linkedin-archetypes.md && wc -l references/linkedin-archetypes.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && sed -n '1,16p;160,170p;206,212p' references/linkedin-archetypes.md
Write: <work>/2026-12-16-haiku/r2/ws/w59452288/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && python3 scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/w59452288/linkedin_post.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/quality-control.md
```
