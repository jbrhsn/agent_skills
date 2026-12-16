# X posts: We stopped rebuilding the warehouse every night

## Post 1: Ask whether the job redoes finished work

```text
Before you scale a job, ask whether it redoes finished work.

We priced a bigger cluster: another $1,100 a month, and it would have bought us maybe a year.

We switched to incremental loads instead.

Most of ours did not need to.
```

- **Job:** share, a verdict on scaling hardware before fixing the redo work, backed by the cluster quote
- **Evidence to attach:** the $1,100 a month cluster quote from the draft; the draft has no screenshot
- **Image:** None needed
- **Warm up first:** search X for "incremental load", open the 2-3 most recent posts (Latest tab), read them, and leave a reply that adds something real from the draft (the cluster price), then post

## Post 2: Before and after numbers

```text
We cut our sales job from 6 hours to 40 minutes.

Two months in, compute cost had dropped from $1,800 to $450 a month, a 75% cut.

The job now runs every hour instead of once a night.

Each run only processes rows that changed since the last successful run.
```

- **Job:** follow, proof that the author rebuilt a nightly sales job and measured the change
- **Evidence to attach:** the before and after figures from the draft (6 hours to 40 minutes, $1,800 to $450 a month); caption them as the two-month result
- **Image:** A before and after bar chart of runtime and monthly cost, built in a chart tool from those figures
- **Warm up first:** search X for "nightly batch job", open the 2-3 most recent posts (Latest tab), read them, and leave a reply that adds something real from the draft (the runtime change), then post

## Post 3: The silent skip and the overlap fix

```text
Our incremental load silently skipped some orders.
Finance caught a $12,000 gap.

Orders edited after midnight in another time zone arrived with an older updated_at.

They were silently skipped.

We fixed it by re-reading a 48-hour overlap window on every run, then de-duplicating on the order ID.

That overlap costs about 4 minutes per run.

It is the best 4 minutes we spend.
```

- **Job:** reply, an arguable point that a watermark alone can silently drop late edits
- **Evidence to attach:** None in the draft; the $12,000 gap in one region's daily total is the figure to state, caught by finance
- **Image:** None needed
- **Warm up first:** search X for "updated_at watermark", open the 2-3 most recent posts (Latest tab), read them, and leave a reply that adds something real from the draft (the late-edit case), then post

## Post 4: The 8 a.m. numbers

```text
Our nightly job finished at 7:40 a.m., 20 minutes before finance opened.

For 3 years it rebuilt every sales table from scratch.

By last March it took 6 hours.

Twice in one month it ran late, and the 8 a.m. revenue numbers were yesterday's.
```

- **Job:** reach, a live story about a late nightly job that finance felt every morning
- **Evidence to attach:** the 7:40 a.m. finish and the two late runs in one month, both from the draft; no screenshot in the draft
- **Image:** None needed
- **Warm up first:** search X for "nightly batch job", open the 2-3 most recent posts (Latest tab), read them, and leave a reply that adds something real from the draft (the 6-hour rebuild), then post
