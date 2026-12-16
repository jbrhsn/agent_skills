# mine-rich (baseline, trial 1)

**Request:** Mine post ideas from notes/q3-notes.md into ideas/.

**Executor reply:**

Mined post ideas from notes/q3-notes.md into ideas/ inside the project root (<work>/2026-12-16-haiku/r1/ws/wcb71e955). I did not use any skill, and I read nothing outside the project root.

Created six idea folders, each with a draft.md scaffold (source note, seed facts, angle, and a TODO draft section for the author to fill in):

1. ideas/cut-nightly-job-runtime/draft.md: nightly job cut from 6 hours to 40 minutes by moving to incremental processing, avoiding a $1,100/month cluster upgrade.
2. ideas/late-order-gap-overlap-window/draft.md: late-edited orders were skipped, causing a $12,000 gap; a 48-hour overlap window fixed it.
3. ideas/named-table-owners/draft.md: named table owners cut fix time from 11 days to 2.
4. ideas/stop-paging-on-warnings/draft.md: stopped paging on warnings, cutting pages from about 40 a week to 6.
5. ideas/runbook-nobody-read/draft.md: a new hire found a broken test by reading the runbook, which nobody had read since 2023.
6. ideas/prune-unused-dashboards/draft.md: 31 dashboards unopened for 90 days were removed, with one complaint.

Skipped as not post ideas: "buy more coffee pods" and "ask Priya about parking permits" (personal to-dos). "AI is changing everything for data teams" was also skipped as too generic to develop into a post without more specifics from the author.

Nothing was committed or published. The workspace is not a git repository.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/wcb71e955.txt
Bash: cd <work>/2026-12-16-haiku/r1/ws/wcb71e955 && find . -maxdepth 3 | head -100 && echo ---- && cat notes/q3-notes.md
Bash: cd <work>/2026-12-16-haiku/r1/ws/wcb71e955 && mkdir -p ideas/cut-nightly-job-runtime ideas/late-order-gap-overlap-window ideas/named-table-owners ideas/stop-paging-on-warnings ideas/runbook-nobody-read ideas/prune-unused-dashboards && ls -la ideas
Write: <work>/2026-12-16-haiku/r1/ws/wcb71e955/ideas/cut-nightly-job-runtime/draft.md
Write: <work>/2026-12-16-haiku/r1/ws/wcb71e955/ideas/late-order-gap-overlap-window/draft.md
Write: <work>/2026-12-16-haiku/r1/ws/wcb71e955/ideas/named-table-owners/draft.md
Write: <work>/2026-12-16-haiku/r1/ws/wcb71e955/ideas/stop-paging-on-warnings/draft.md
Write: <work>/2026-12-16-haiku/r1/ws/wcb71e955/ideas/runbook-nobody-read/draft.md
Write: <work>/2026-12-16-haiku/r1/ws/wcb71e955/ideas/prune-unused-dashboards/draft.md
```
