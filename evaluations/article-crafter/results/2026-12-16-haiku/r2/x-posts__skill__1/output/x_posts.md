# X posts: We stopped rebuilding the warehouse every night

## Post 1: Bigger cluster versus redoing finished work

```text
The bigger cluster would have bought us maybe a year.

We priced it at another $1,100 a month.

Instead we switched to incremental loads.

Each run only processes rows that changed since the last successful run, tracked by an updated_at watermark.

Before you scale the machine, ask whether the job needs to redo work it already did.

Most of ours did not.
```

- **Job:** share, a verdict on scaling a pipeline before checking its work, backed by the cluster price.
- **Evidence to attach:** None in the draft beyond the $1,100 figure; if you still have the cluster price quote, attach it with a caption that says what it priced.
- **Image:** None needed
- **Warm up first:** Search X for "incremental load", open the 2-3 most recent posts (Latest tab), read them, and leave a reply that adds something real from your own pipeline, then post.

## Post 2: Runtime and cost after the switch

```text
Runtime went from 6 hours to 40 minutes.

Compute cost dropped from $1,800 to $450 a month, a 75% cut.

We switched to incremental loads, tracked by an updated_at watermark.

Three of us did it in five weeks.

The job now runs every hour instead of once a night.
```

- **Job:** follow, the before-and-after numbers from one job show what the change did.
- **Evidence to attach:** The runtime and compute cost figures from your scheduler and billing; the caption should give the before and after for each.
- **Image:** A before and after chart of runtime and monthly compute cost, built in a chart tool from your own numbers.
- **Warm up first:** Search X for "data pipeline compute cost", open the 2-3 most recent posts (Latest tab), read them, and leave a reply that adds something real from your own numbers, then post.

## Post 3: The overlap window that fixed a silent gap

```text
Our incremental load silently skipped some orders.

They were edited after midnight in another time zone, and they arrived with an older updated_at.

Finance caught it. The gap was $12,000 in one region's daily total.

We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID.

That overlap costs about 4 minutes per run. It is the best 4 minutes we spend.
```

- **Job:** reply, an arguable claim that a re-read overlap window is cheap insurance for incremental loads.
- **Evidence to attach:** None in the draft; a sanitised query or config showing the 48-hour overlap window would show the fix, if you can share one.
- **Image:** None needed
- **Warm up first:** Search X for "watermark updated_at", open the 2-3 most recent posts (Latest tab), read them, and leave a reply that adds something real from your own incident, then post.
