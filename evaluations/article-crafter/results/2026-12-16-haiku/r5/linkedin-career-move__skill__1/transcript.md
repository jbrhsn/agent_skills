# linkedin-career-move (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**

Adapted draft.md for LinkedIn.

**Saved:** <work>/2026-12-16-haiku/r5/ws/w0fd78a22/linkedin_post.md (relative to the project root: `linkedin_post.md`)

**Gaps:** The draft ends with a note asking the editor to say the chatbot "now resolves 90% of tickets". That figure is not in the draft, so I left it out. The author should add it only if it is a real, sourced number. No other unsupported claims.

**Failed checks:** None. The output checker (`scripts/check_output.py`) passes after one line split. The quality-control checks pass.

**Rewrite these yourself:** None needed. Every sentence is the draft's own wording. The changes are a reordering of the first two sentences, splits at line breaks, and the arrow markers on the three problem items.

**Platform:**
- Archetype: A13, "Lesson from a career move" (story family, expectation flip). It is built to earn saves.
- Metric to watch: saves at 7 days.
- Visual: none supported by the draft.
- Numbers without a baseline: "9 days" (the policy change) has no baseline, and "about a third of products" is the only proportion given.

**Images:** Not requested. Want AI image prompts for this post? Ask with the number of images.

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
