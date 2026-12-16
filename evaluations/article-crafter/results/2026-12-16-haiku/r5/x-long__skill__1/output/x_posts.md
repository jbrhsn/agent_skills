# X posts: We stopped rebuilding the warehouse every night

## Post 1: incremental loads instead of a bigger cluster

```text
For three years our nightly job rebuilt every sales table from scratch.
By last March it took 6 hours and finished at 7:40 a.m., twenty minutes before the finance team opened their dashboards.
Twice in one month it ran late and the 8 a.m. revenue numbers were yesterday's.

The obvious fix was a bigger cluster.
We priced it: another $1,100 a month, and it would have bought us maybe a year.

Instead we switched to incremental loads.
Each run only processes rows that changed since the last successful run, tracked by an updated_at watermark.
Three of us did it in five weeks.

The results after two months:

- Runtime went from 6 hours to 40 minutes.
- Compute cost dropped from $1,800 to $450 a month, a 75% cut.
- The job now runs every hour instead of once a night.

It was not clean.
In week two we found that orders edited after midnight in another time zone arrived with an older updated_at and were silently skipped.
Finance caught it: a $12,000 gap in one region's daily total.
We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID.
That overlap costs us about 4 minutes per run and it is the best 4 minutes we spend.

What I would tell other data teams: before you scale the machine, ask whether the job needs to redo work it already did.
Most of ours did not.
```

- **Job:** share, a verdict that a bigger machine is the wrong first fix for a job that redoes finished work, backed by the draft's numbers.
- **Evidence to attach:** None in the draft beyond the figures in the post; a billing screenshot showing the $1,800 and $450 monthly compute costs would be the strongest proof, if the author has one, captioned with the 75% cut.
- **Image:** A before and after bar chart of the monthly compute cost, built in a chart tool, or "None needed".
- **Warm up first:** Search X for "incremental loads", open the 2-3 most recent posts (Latest tab), read them, and leave a reply that adds something real from the draft, such as the time zone case where orders arrived with an older updated_at, then post.
