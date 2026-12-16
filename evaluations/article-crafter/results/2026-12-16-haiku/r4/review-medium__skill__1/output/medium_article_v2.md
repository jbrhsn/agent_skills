# Our nightly job went from 6 hours to 40 minutes

### Incremental loads cut compute cost from $1,800 to $450 a month.

For three years our nightly job rebuilt every sales table from scratch. By last March it took 6 hours and finished at 7:40 a.m., twenty minutes before the finance team opened their dashboards. Twice in one month it ran late and the 8 a.m. revenue numbers were yesterday's.

## Incremental loads only process changed rows

We switched to incremental loads. Each run only processes rows that changed since the last successful run. Runtime went from 6 hours to 40 minutes.

## The first version silently skipped late edits

In week two we found that orders edited after midnight in another time zone arrived with an older updated_at and were silently skipped. Finance caught it: a $12,000 gap in one region's daily total. We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID. That overlap costs us about 4 minutes per run and it is the best 4 minutes we spend.

## Before you scale the machine

Ask whether the job needs to redo work it already did. Most of ours did not.
