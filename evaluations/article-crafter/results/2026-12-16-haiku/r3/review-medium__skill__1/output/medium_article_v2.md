# We stopped rebuilding the warehouse every night

### Ask whether the job needs to redo work it already did.

For three years our nightly job rebuilt every sales table from scratch.

## The nightly job rebuilt every sales table from scratch

Our nightly job rebuilt every sales table from scratch and it had become slow. Sometimes the numbers were late.

## Instead we switched to incremental loads

We switched to incremental loads. Each run only processes rows that changed since the last successful run. Runtime went from 6 hours to 40 minutes.

It was not clean. In week two we found that orders edited after midnight in another time zone arrived with an older updated_at and were silently skipped. Finance caught it: a $12,000 gap in one region's daily total.

We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID. That overlap costs us about 4 minutes per run and it is the best 4 minutes we spend.

What I would tell other data teams: before you scale the machine, ask whether the job needs to redo work it already did. Most of ours did not.
