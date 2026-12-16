Our nightly job took 6 hours and finished 20 minutes before finance opened their dashboards.
Twice in one month, the 8 a.m. revenue numbers were yesterday's.

We recently made some changes to how our nightly job works.

Instead of rebuilding everything every night, we switched to incremental loads.

Runtime went from 6 hours to 40 minutes.
Compute cost fell from $1,800 to $450 a month, a 75% cut.

Orders edited after midnight in another time zone were silently skipped, and finance found a $12,000 gap.

Before you scale the machine, ask whether the job needs to redo work it already did.
