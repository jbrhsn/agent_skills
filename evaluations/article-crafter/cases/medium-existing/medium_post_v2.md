# We Stopped Rebuilding Our Warehouse Every Night

### Incremental loads cut our runtime from 6 hours to 40 minutes and our compute bill by 75%. The first version also left a $12,000 hole in finance's numbers.

For three years our nightly job rebuilt every sales table from scratch. By last March it took 6 hours and finished at 7:40 a.m., 20 minutes before the finance team opened their dashboards.

This is the story of how we stopped doing that without buying a bigger cluster, what it saved, and the bug it introduced. If you run a full rebuild that keeps getting slower, the lesson is short: before you scale the machine, ask whether the job needs to redo work it already did.

## A 6-hour job with a 20-minute margin

A 20-minute margin is not a margin. Twice in one month the job ran late, and the 8 a.m. revenue numbers finance looked at were yesterday's.

## The bigger cluster we did not buy

The obvious fix was more hardware. We priced it: another $1,100 a month.

It would have bought us maybe a year.

I think most pipeline performance problems are design problems, not hardware problems. Ours was. The job was slow because it rebuilt every table every night, including all the rows that had not changed since the night before.

## What incremental loads changed

We switched to incremental loads. Each run only processes rows that changed since the last successful run, tracked by an updated_at watermark.

Three of us did it in 5 weeks. The results after 2 months:

- Runtime went from 6 hours to 40 minutes.
- Compute cost dropped from $1,800 to $450 a month, a 75% cut.
- The job now runs every hour instead of once a night.

## The bug: edits that arrived with an old timestamp

It was not clean.

In week 2 we found that orders edited after midnight in another time zone arrived with an older updated_at. The watermark had already moved past that timestamp, so those rows were silently skipped.

Finance caught it, not us: a $12,000 gap in one region's daily total.

That is the trade you make with a watermark. A full rebuild is slow, but it cannot miss a row. An incremental load is only as good as the timestamp it trusts, and ours did not mean what we assumed it meant.

## The 4 minutes we are glad to spend

The fix was boring. Every run now re-reads a 48-hour overlap window and de-duplicates on the order ID.

Late-arriving edits land inside the window and get picked up on a later run. Rows that are read twice collapse into one by order ID.

That overlap costs us about 4 minutes per run. It is the best 4 minutes we spend.

## Before you scale the machine

What I would tell another team: before you scale the machine, ask whether the job needs to redo work it already did.

Most of ours did not.
