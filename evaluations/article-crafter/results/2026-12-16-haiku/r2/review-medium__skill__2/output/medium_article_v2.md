# We stopped rebuilding the warehouse every night

### Each run only processes the rows that changed, and it finishes in 40 minutes.

For three years our nightly job rebuilt every sales table from scratch and it had become slow. Sometimes the numbers were late.

## The obvious fix was a bigger cluster

We priced it: another $1,100 a month, and it would have bought us maybe a year.

## Each run only processes rows that changed

We switched to incremental loads. Each run only processes rows that changed since the last successful run. Runtime went from 6 hours to 40 minutes.

In week two we found that orders edited after midnight in another time zone arrived with an older updated_at and were silently skipped. Finance caught it: a $12,000 gap in one region's daily total. We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID. That overlap costs us about 4 minutes per run.

## Before you scale the machine

What I would tell other data teams: ask whether the job needs to redo work it already did. Most of ours did not.
