Our incremental load silently skipped orders edited after midnight in another time zone.
3 of us moved the nightly job to incremental loads in 5 weeks.

For 3 years our nightly job rebuilt every sales table from scratch.
By last March it took 6 hours.
It finished at 7:40 a.m., 20 minutes before the finance team opened their dashboards.

The obvious fix was a bigger cluster.
We priced it: another $1,100 a month, and it would have bought us maybe a year.

Instead, each run only processes rows that changed since the last successful run, tracked by an updated_at watermark.

In week 2 we found that orders edited after midnight in another time zone arrived with an older updated_at.
They were silently skipped.
Finance caught it: a $12,000 gap in one region's daily total.

We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID.
That overlap costs us about 4 minutes per run.
It is the best 4 minutes we spend.

The results after 2 months:
→ Runtime went from 6 hours to 40 minutes.
→ Compute cost dropped from $1,800 to $450 a month, a 75% cut.
→ The job now runs every hour instead of once a night.

What I would tell other data teams:
Before you scale the machine, ask whether the job needs to redo work it already did.
Most of ours did not.

Has an incremental job ever quietly dropped rows on you?
