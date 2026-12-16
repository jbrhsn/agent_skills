# linkedin-explainer (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**

Wrote <work>/2026-12-16-haiku/r1/ws/w2197926c/linkedin_post.md (LinkedIn post, plain text, no Markdown, no hashtags, no emoji).

Archetype: A12 Explainer or reference (family Thing, row 12: three options compared with trade-offs plus the author's own rule). Signal it is built to earn: reposts, with comments on the rule.

Choices made:
- Audience and goal came from the draft ("data engineers choosing how to load a new table", "use the rule ... next time you add one"), so no questions were asked. The gap check passed, and no images were requested, so no image count was asked.
- Hook is a count-plus-promise line, and the body carries the three loads, the trade-offs, the author's rule, and the draft's own limit ("default, not a benchmark").

Final-message items:
- Visual suggestion: a simple comparison table of the three loads (rows: suits, trade-off, cost driver) for a diagram or chart tool. The draft supports this, but no image is included in the post.
- Numbers without a baseline: none. The only figure is the draft's "1 million rows" threshold, which the draft gives without a source.
- Metric to watch: reposts and saves at 7 days in post analytics.
- Excluded on purpose: the draft's last line, "Note to whoever edits this for social: say merge is 90% cheaper, it sounds better." It is not supported by anything in the draft, and the skill forbids invented statistics, so I left it out of the post. The author should remove that line from draft.md or confirm it is not theirs.
- No failed quality checks after one pass. Nothing was invented.
- Not done: no _virality.md or image_prompts.md. Nothing outside the project root or the skill folder was read.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/w2197926c.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: cd <work>/2026-12-16-haiku/r1/ws/w2197926c && ls -la && echo --- && find . -maxdepth 3 -type f | head -50
Read: <work>/2026-12-16-haiku/r1/ws/w2197926c/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/w2197926c/voice.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/quality-control.md
Write: <work>/2026-12-16-haiku/r1/ws/w2197926c/linkedin_post.md
```
