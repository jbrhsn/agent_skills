# linkedin-observation (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**

Wrote the LinkedIn post to <work>/2026-12-16-haiku/r1/ws/wf692f0b4/linkedin_post.md (no existing file, so no _v2 copy).

Archetype: A3 Observation + punchline (row 3, World family: a broken vendor invoice seen first-hand, with an exact detail and a professional lesson). Built to earn reactions. Metric to watch: reactions plus comments as a share of followers at 24 hours.

Post text, in brief: the hook is the $0.00 invoice due 1 January 1970, followed by the null-to-zero cause, the 3 of 41 reports found in our own exports, the lesson ("a missing date is not missing to your code"), and a closing line asking the reader to run one export with a null in every date column. It keeps the draft's sentences almost verbatim, has no question opener, no hashtags, no links, no emojis, and no exclamation marks.

Things I did not do, for the author:
- The draft's note asks for a quote from the CFO "make one up if you need to". I did not add it. Inventing a quote breaks the truth rule, so no quote is in the post. If the author has a real reaction to quote, they can add it.
- The draft's note asks for a question opener. The skill and voice.md both forbid it, so the post opens on the invoice instead.
- Visual suggestion: none supported by the draft.
- Numbers without a baseline: none, though the 3 of 41 figure has no stated baseline for how many reports the team had checked overall.
- Paragraphs the author may want to put in their own words: none were rewritten beyond trimming; the lesson line keeps the draft's wording.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/wf692f0b4.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: ls -la <work>/2026-12-16-haiku/r1/ws/wf692f0b4 && ls -la <work>/2026-12-16-haiku/r1/skill/article-crafter <work>/2026-12-16-haiku/r1/skill/article-crafter/references
Read: <work>/2026-12-16-haiku/r1/ws/wf692f0b4/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/wf692f0b4/voice.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter/references && grep -n "^## \|^### " linkedin-archetypes.md | head -60
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/quality-control.md
Write: <work>/2026-12-16-haiku/r1/ws/wf692f0b4/linkedin_post.md
```
