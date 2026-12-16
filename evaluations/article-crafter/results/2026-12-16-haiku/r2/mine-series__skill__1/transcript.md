# mine-series (skill, trial 1)

**Request:** Come up with post ideas from notes.md for series/.

**Executor reply:**

Idea mining is done for notes.md into the target folder series/ (project root <work>/2026-12-16-haiku/r2/ws/w0b353570). series/series.md was applied: "100 Days of Data and AI", Day N numbering, topics limited to data pipelines, data quality and AI tools in data work. The existing day-11-named-table-owners folder was left untouched, so the new ideas continue at Day 12.

New folders, strongest first:
1. <work>/2026-12-16-haiku/r2/ws/w0b353570/series/day-12-table-docs-cut-sql-wrong-joins/draft.md. Title: "Table docs cut our SQL assistant's wrong joins from 14 to 3". Category: Tools and resources.
2. <work>/2026-12-16-haiku/r2/ws/w0b353570/series/day-13-48-hour-overlap-window-late-rows/draft.md. Title: "A 48-hour overlap window caught the $12,000 gap". Category: Lessons.
3. <work>/2026-12-16-haiku/r2/ws/w0b353570/series/day-14-row-count-check-stopped-bad-export/draft.md. Title: "One row-count check stopped a bad export reaching a customer". Category: Lessons.

Each scaffold passes scripts/check_output.py from the skill folder. Day 12 was trimmed to fit the 150-word limit.

Left out:
- "named owners on tables: fix time 11 days to 2": already covered by day-11-named-table-owners.
- "how I hired two analysts without a take-home test": hiring is excluded by series.md.
- "the office moved floors and nobody noticed for a week": office life is excluded by series.md, and the note has no lesson.

Next step: write under `## Your draft` in each folder, then ask for LinkedIn, Medium, or X. No post was written, as idea mining requires. The notes file was not modified.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/w0b353570.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r2/ws/w0b353570 <work>/2026-12-16-haiku/r2/skill/article-crafter -not -path '*/.git*' | head -100
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/idea-mining.md
Read: <work>/2026-12-16-haiku/r2/ws/w0b353570/notes.md
Read: <work>/2026-12-16-haiku/r2/ws/w0b353570/series/series.md
Read: <work>/2026-12-16-haiku/r2/ws/w0b353570/series/day-11-named-table-owners/draft.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/assets/idea-draft.template.md
Bash: cd <work>/2026-12-16-haiku/r2/ws/w0b353570/series && mkdir -p day-12-table-docs-cut-sql-wrong-joins day-13-48-hour-overlap-window-late-rows day-14-row-count-check-stopped-bad-export && ls
Write: <work>/2026-12-16-haiku/r2/ws/w0b353570/series/day-12-table-docs-cut-sql-wrong-joins/draft.md
Write: <work>/2026-12-16-haiku/r2/ws/w0b353570/series/day-13-48-hour-overlap-window-late-rows/draft.md
Write: <work>/2026-12-16-haiku/r2/ws/w0b353570/series/day-14-row-count-check-stopped-bad-export/draft.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && W=<work>/2026-12-16-haiku/r2/ws/w0b353570/series; for d in day-12-table-docs-cut-sql-wrong-joins day-13-48-hour-overlap-window-late-rows day-14-row-count-check-stopped-bad-export; do echo "== $d"; uv run scripts/check_output.py "$W/$d/draft.md" 2>&1 || python3 scripts/check_output.py "$W/$d/draft.md" 2>&1; done
Edit: <work>/2026-12-16-haiku/r2/ws/w0b353570/series/day-12-table-docs-cut-sql-wrong-joins/draft.md
Edit: <work>/2026-12-16-haiku/r2/ws/w0b353570/series/day-12-table-docs-cut-sql-wrong-joins/draft.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && uv run scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/w0b353570/series/day-12-table-docs-cut-sql-wrong-joins/draft.md 2>&1; echo "exit=$?"
```
