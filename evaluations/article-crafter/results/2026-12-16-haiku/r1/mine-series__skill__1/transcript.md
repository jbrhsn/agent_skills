# mine-series (skill, trial 1)

**Request:** Come up with post ideas from notes.md for series/.

**Executor reply:**

Mined notes.md into post ideas for the series/ folder, following the article-crafter idea-mining mode. Three new folders were created in <work>/2026-12-16-haiku/r1/ws/wa6a75f41/series/, numbered Day 12 to 14 to continue from the existing day-11-named-table-owners folder, strongest first:

1. day-12-table-docs-cut-wrong-joins (Tools and resources). Title: "Table docs cut our SQL assistant's wrong joins from 14 to 3". Shape: before and after. Path: <work>/2026-12-16-haiku/r1/ws/wa6a75f41/series/day-12-table-docs-cut-wrong-joins/draft.md
2. day-13-overlap-window-caught-12000-gap (How-to). Title: "A 48-hour overlap window caught a $12,000 gap in late rows". No shape line, because the notes do not hold one. Path: <work>/2026-12-16-haiku/r1/ws/wa6a75f41/series/day-13-overlap-window-caught-12000-gap/draft.md
3. day-14-row-count-check-blocked-bad-export (Lessons). Title: "A row-count check blocked a bad export before customers saw it". Shape: story. Path: <work>/2026-12-16-haiku/r1/ws/wa6a75f41/series/day-14-row-count-check-blocked-bad-export/draft.md

Each draft.md has the series line, idea, angle, For line (reader, and what they should do afterwards, per series.md's "learner can try this week" rule), the quote from notes, and 4 questions, including concrete-detail and first-hand prompts. Each ends at "## Your draft" with nothing written under it. The author writes the draft there first, then asks for LinkedIn, Medium, or X.

Left out:
- "named owners on tables: fix time 11 days to 2" repeats the existing day-11 idea.
- "how I hired two analysts without a take-home test" is about hiring, which series.md excludes.
- "the office moved floors and nobody noticed for a week" is office life, which series.md excludes.

No voice.md was read or created, because idea mining does not use it. Nothing was written outside series/ and no notes.md or series.md was modified.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/wa6a75f41.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r1/ws/wa6a75f41 -not -path '*/.git*' | head -200
Bash: find <work>/2026-12-16-haiku/r1/ws/wa6a75f41 -not -path '*/.git*' | head -200
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/idea-mining.md
Read: <work>/2026-12-16-haiku/r1/ws/wa6a75f41/notes.md
Read: <work>/2026-12-16-haiku/r1/ws/wa6a75f41/series/series.md
Read: <work>/2026-12-16-haiku/r1/ws/wa6a75f41/series/day-11-named-table-owners/draft.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/assets/idea-draft.template.md
Bash: mkdir -p <work>/2026-12-16-haiku/r1/ws/wa6a75f41/series/day-12-table-docs-cut-wrong-joins <work>/2026-12-16-haiku/r1/ws/wa6a75f41/series/day-13-overlap-window-caught-12000-gap <work>/2026-12-16-haiku/r1/ws/wa6a75f41/series/day-14-row-count-check-blocked-bad-export
Write: <work>/2026-12-16-haiku/r1/ws/wa6a75f41/series/day-12-table-docs-cut-wrong-joins/draft.md
Write: <work>/2026-12-16-haiku/r1/ws/wa6a75f41/series/day-13-overlap-window-caught-12000-gap/draft.md
Write: <work>/2026-12-16-haiku/r1/ws/wa6a75f41/series/day-14-row-count-check-blocked-bad-export/draft.md
```
