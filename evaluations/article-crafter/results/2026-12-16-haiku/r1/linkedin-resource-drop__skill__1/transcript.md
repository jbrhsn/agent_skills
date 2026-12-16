# linkedin-resource-drop (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**

Wrote the LinkedIn post: <work>/2026-12-16-haiku/r1/ws/wa8e92032/linkedin_post.md

Goal taken as option 1 (download the free playbook and use it on a nightly batch job). Archetype: A7 Resource drop, built to earn reactions and saves. The post keeps the draft's sentences and its six-part list, and ends on the link.

Left out on purpose: the draft's note to "say it saves 90% of compute". The draft gives no baseline for it, so it would be an invented figure.

Checks: the draft holds every number and name used (6 parts, about 40 pages, 5 weeks, $12,000, 48-hour window, week two). No hashtags, emojis, or Markdown beyond the plain numbered list. No line or paragraph is over the LinkedIn limits.

Caveat for the author: the post makes no claim about results beyond the draft. The draft gives no before-and-after figures for the move from full rebuilds to incremental loads, so none are stated. The $12,000 gap is a cost, not a saving.

Final-message items: no image is supported by the draft beyond a cover or contents-page graphic for a design tool. The metric to watch is reactions plus comments as a share of followers at 24 hours.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/wa8e92032.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: ls -la <work>/2026-12-16-haiku/r1/ws/wa8e92032 && find <work>/2026-12-16-haiku/r1/skill/article-crafter -type f
Read: <work>/2026-12-16-haiku/r1/ws/wa8e92032/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/wa8e92032/voice.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter/references && grep -n "^## " linkedin-archetypes.md | head -40
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter/references && sed -n '83,93p' linkedin-archetypes.md && sed -n '206,230p' linkedin-archetypes.md && echo ---QC--- && cat quality-control.md | head -80
Write: <work>/2026-12-16-haiku/r1/ws/wa8e92032/linkedin_post.md
```
