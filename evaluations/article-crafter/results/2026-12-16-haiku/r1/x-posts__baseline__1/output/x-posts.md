1/3 The nightly job rebuilt every sales table from scratch and finished 20 minutes before finance opened their dashboards. A bigger cluster would have bought us maybe a year. We switched to incremental loads and cut runtime from 6 hours to 40 minutes.

2/3 Incremental loads bit us in week two. Orders edited after midnight in another time zone had older updated_at values and were silently skipped: a $12,000 gap in one region's daily total. The fix was a 48-hour overlap window and dedupe on order ID, 4 minutes a run. Worth it.

3/3 Before you scale the machine, ask whether the job needs to redo work it already did. Most of ours did not. Compute dropped from $1,800 to $450 a month, a 75% cut, and the job now runs hourly instead of once a night.
