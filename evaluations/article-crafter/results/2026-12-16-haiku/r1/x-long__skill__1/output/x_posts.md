# X posts: We stopped rebuilding the warehouse every night

## Post 1: Incremental loads instead of a bigger cluster

```text
We stopped rebuilding the warehouse every night.
The obvious fix was a bigger cluster, and it would have bought us maybe a year.

For three years our nightly job rebuilt every sales table from scratch.

By last March it took 6 hours and finished at 7:40 a.m., twenty minutes before the finance team opened their dashboards.

Twice in one month it ran late and the 8 a.m. revenue numbers were yesterday's.

We priced the cluster: another $1,100 a month.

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

That overlap costs us about 4 minutes per run, and it is the best 4 minutes we spend.

What I would tell other data teams: before you scale the machine, ask whether the job needs to redo work it already did.

Most of ours did not.
```

- **Job:** follow, a result story about replacing a bigger cluster with incremental loads
- **Evidence to attach:** None in the draft beyond the figures in the post. A before and after screenshot of the job's run history or cost report would prove the runtime and cost change, and the author would have to supply it.
- **Image:** None needed
- **Warm up first:** search X for "incremental loads", open the 2-3 most recent posts (Latest tab), read them, and leave a reply that adds something real from your own pipeline experience, then post.
