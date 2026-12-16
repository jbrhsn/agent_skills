# mine-rich (skill, trial 1)

**Request:** Mine post ideas from notes/q3-notes.md into ideas/.

**Executor reply:**

Mined notes/q3-notes.md into ideas/ under the project root <work>/2026-12-16-haiku/r1/ws/w3680ae1b. The target folder did not exist and was created. No series.md is present, so no series was applied. Notes were not modified.

Six new idea folders, strongest first, each with a draft.md scaffold (the Series line was removed since there is no series.md):

1. ideas/late-edited-orders-cost-12000-gap/draft.md: "Late-edited orders cost us a $12,000 gap" (Mistakes)
2. ideas/fixing-nightly-job-beat-cluster-upgrade/draft.md: "Fixing the nightly job beat a $1,100 a month cluster upgrade" (Lessons)
3. ideas/naming-table-owners-cut-fix-time/draft.md: "Naming an owner for each table cut fix time from 11 days to 2" (Lessons)
4. ideas/paging-only-on-failures-cut-pages/draft.md: "Paging only on failures cut on-call pages from 40 to 6 a week" (Lessons)
5. ideas/killed-31-unused-dashboards/draft.md: "We killed 31 unused dashboards, and one person complained" (Lessons)
6. ideas/unread-runbook-found-broken-test/draft.md: "Our runbook went unread since 2023 until a new hire found a broken test" (Turning points)

Mostly lessons and mistakes, so the category mix is thin. Idea 6 is the weakest and may read as thin; its scaffold says so only implicitly.

Left out:
- "Buy more coffee pods for the office": logistics, not a post idea.
- "Ask Priya about parking permits": a task, not a post idea.
- "AI is changing everything for data teams": a topic label that is not traceable to a specific line in the notes.

Next step: write under `## Your draft` in the idea you want, then ask for LinkedIn, Medium, or X. No draft text has been written for you, and no platform file was created.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/w3680ae1b.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r1/ws/w3680ae1b -not -path '*/.git*' | head -200
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/idea-mining.md
Read: <work>/2026-12-16-haiku/r1/ws/w3680ae1b/notes/q3-notes.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/assets/idea-draft.template.md
Bash: cd <work>/2026-12-16-haiku/r1/ws/w3680ae1b && mkdir -p ideas/late-edited-orders-cost-12000-gap ideas/fixing-nightly-job-beat-cluster-upgrade ideas/naming-table-owners-cut-fix-time ideas/paging-only-on-failures-cut-pages ideas/killed-31-unused-dashboards ideas/unread-runbook-found-broken-test && ls -la ideas
Write: <work>/2026-12-16-haiku/r1/ws/w3680ae1b/ideas/late-edited-orders-cost-12000-gap/draft.md
Write: <work>/2026-12-16-haiku/r1/ws/w3680ae1b/ideas/fixing-nightly-job-beat-cluster-upgrade/draft.md
Write: <work>/2026-12-16-haiku/r1/ws/w3680ae1b/ideas/naming-table-owners-cut-fix-time/draft.md
Write: <work>/2026-12-16-haiku/r1/ws/w3680ae1b/ideas/paging-only-on-failures-cut-pages/draft.md
Write: <work>/2026-12-16-haiku/r1/ws/w3680ae1b/ideas/killed-31-unused-dashboards/draft.md
Write: <work>/2026-12-16-haiku/r1/ws/w3680ae1b/ideas/unread-runbook-found-broken-test/draft.md
```
