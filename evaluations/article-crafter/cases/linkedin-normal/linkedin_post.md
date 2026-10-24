Our nightly warehouse rebuild took 6 hours. It finished at 7:40 a.m., 20 minutes before finance opened their dashboards.

Twice in one month it ran late, and the 8 a.m. revenue numbers were yesterday's.

The obvious fix was a bigger cluster. We priced it: another $1,100 a month, and it would have bought us maybe a year.

Instead we switched to incremental loads. Each run only processes rows that changed since the last successful run, tracked by an updated_at watermark.

Three of us did it in 5 weeks. After 2 months:

- Runtime went from 6 hours to 40 minutes.
- Compute cost dropped from $1,800 to $450 a month, a 75% cut.
- The job runs every hour instead of once a night.

It was not clean.

In week 2 we found that orders edited after midnight in another time zone arrived with an older updated_at. They were silently skipped.

Finance caught it: a $12,000 gap in one region's daily total.

The fix was boring. Every run now re-reads a 48-hour overlap window and de-duplicates on the order ID.

That overlap costs us about 4 minutes per run. It is the best 4 minutes we spend.

Before you scale the machine, ask whether the job needs to redo work it already did. Most of ours did not.

Which job in your stack still redoes yesterday's work every night?
