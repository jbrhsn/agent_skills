# linkedin-career-move (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**



**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r5/prompts/w0fd78a22.txt
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r5/ws/w0fd78a22 <work>/2026-12-16-haiku/r5/skill/article-crafter -type f | head -100
Read: <work>/2026-12-16-haiku/r5/ws/w0fd78a22/draft.md
Read: <work>/2026-12-16-haiku/r5/ws/w0fd78a22/voice.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/linkedin-archetypes.md
Write: <work>/2026-12-16-haiku/r5/ws/w0fd78a22/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r5/skill/article-crafter && python3 scripts/check_output.py <work>/2026-12-16-haiku/r5/ws/w0fd78a22/linkedin_post.md
Edit: <work>/2026-12-16-haiku/r5/ws/w0fd78a22/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r5/skill/article-crafter && python3 scripts/check_output.py <work>/2026-12-16-haiku/r5/ws/w0fd78a22/linkedin_post.md && echo CHECK_OK
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/quality-control.md
```
