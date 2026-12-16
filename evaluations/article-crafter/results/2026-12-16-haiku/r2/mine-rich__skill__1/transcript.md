# mine-rich (skill, trial 1)

**Request:** Mine post ideas from notes/q3-notes.md into ideas/.

**Executor reply:**

Mined notes/q3-notes.md into ideas/ in the project root <work>/2026-12-16-haiku/r2/ws/wbdbe20ba. Only the article-crafter skill at the path given in the prompt was used. No series.md exists, so no series was applied. No brainstorming ran, because the notes were supplied. The notes file was not modified. Six idea folders were created, each with a draft.md scaffold that passes the checker and has nothing under "## Your draft" yet. Strongest first:

1. ideas/skipping-late-edits-left-12000-gap/draft.md: "Skipping orders edited after midnight left a $12,000 gap". Category: Mistakes.
2. ideas/incremental-loads-cut-6-hour-job/draft.md: "Incremental loads cut a 6-hour job to 40 minutes". Category: Lessons.
3. ideas/stopping-warning-pages-cut-weekly-pages/draft.md: "Stopping pages for warnings cut 40 a week to 6". Category: Turning points.
4. ideas/named-table-owners-cut-fix-time/draft.md: "Named table owners cut fix time from 11 days to 2". Category: Lessons.
5. ideas/deleting-31-unopened-dashboards/draft.md: "Deleting 31 unopened dashboards drew one complaint". Category: Opinions.
6. ideas/new-hire-runbook-found-broken-test/draft.md: "A new hire read the runbook and found a broken test". Category: Lessons.

Left out:
- "AI is changing everything for data teams": too general, not traceable to a specific line in the notes.
- "buy more coffee pods" and "ask Priya about parking permits": errands, not post ideas.

Next step: write under "## Your draft" in the idea you pick, then ask for LinkedIn, Medium, or X.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/wbdbe20ba.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r2/ws/wbdbe20ba -maxdepth 3 -not -path '*/.git*' | head -100
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/idea-mining.md
Read: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/notes/q3-notes.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/assets/idea-draft.template.md
Bash: ls -la <work>/2026-12-16-haiku/r2/skill/article-crafter/scripts/ <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ 2>&1
Bash: cd <work>/2026-12-16-haiku/r2/ws/wbdbe20ba && mkdir -p ideas/incremental-loads-cut-6-hour-job ideas/skipping-late-edits-left-12000-gap ideas/named-table-owners-cut-fix-time ideas/stopping-warning-pages-cut-weekly-pages ideas/new-hire-runbook-found-broken-test ideas/deleting-31-unopened-dashboards && ls -la ideas && ls ideas/*
Write: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/skipping-late-edits-left-12000-gap/draft.md
Write: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/incremental-loads-cut-6-hour-job/draft.md
Write: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/stopping-warning-pages-cut-weekly-pages/draft.md
Write: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/named-table-owners-cut-fix-time/draft.md
Write: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/new-hire-runbook-found-broken-test/draft.md
Write: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/deleting-31-unopened-dashboards/draft.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && for f in <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/*/draft.md; do echo "== $f"; python3 scripts/check_output.py "$f"; done
Read: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/incremental-loads-cut-6-hour-job/draft.md
Read: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/named-table-owners-cut-fix-time/draft.md
Read: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/new-hire-runbook-found-broken-test/draft.md
Read: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/skipping-late-edits-left-12000-gap/draft.md
Read: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/stopping-warning-pages-cut-weekly-pages/draft.md
Edit: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/incremental-loads-cut-6-hour-job/draft.md
Edit: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/incremental-loads-cut-6-hour-job/draft.md
Edit: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/named-table-owners-cut-fix-time/draft.md
Edit: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/named-table-owners-cut-fix-time/draft.md
Edit: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/new-hire-runbook-found-broken-test/draft.md
Edit: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/new-hire-runbook-found-broken-test/draft.md
Edit: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/skipping-late-edits-left-12000-gap/draft.md
Edit: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/skipping-late-edits-left-12000-gap/draft.md
Edit: <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/stopping-warning-pages-cut-weekly-pages/draft.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && for f in <work>/2026-12-16-haiku/r2/ws/wbdbe20ba/ideas/*/draft.md; do python3 scripts/check_output.py "$f"; done; echo "exit=$?"
```
