# We stopped rebuilding the warehouse every night

### Incremental loads, and the orders they silently skipped

Our nightly job rebuilt every sales table from scratch and it had become slow. Twice in one month it ran late and the 8 a.m. revenue numbers were yesterday's.

## We switched to incremental loads

Each run only processes rows that changed since the last successful run. Runtime went from 6 hours to 40 minutes.

It was not clean. In week two we found that orders edited after midnight in another time zone arrived with an older updated_at and were silently skipped. Finance caught it: a $12,000 gap in one region's daily total. We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID. That overlap costs us about 4 minutes per run and it is the best 4 minutes we spend.

## Check for work the job already did

Before you scale the machine, ask whether the job needs to redo work it already did. Most of ours did not.
