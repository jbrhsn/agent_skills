# X posts: We stopped rebuilding the warehouse every night

## Post 1: Runtime and cost before and after

```text
We cut our sales job's runtime from 6 hours to 40 minutes.

The obvious fix was a bigger cluster. We priced it at another $1,100 a month, and it would have bought us maybe a year.

Instead we switched to incremental loads. Compute cost dropped from $1,800 to $450 a month, a 75% cut.

The job now runs every hour instead of once a night.
```

- **Job:** share, a clear verdict on the cheaper fix, backed by the draft's own before and after figures
- **Evidence to attach:** the runtime and cost figures from the draft (6 hours to 40 minutes, $1,800 to $450 a month); no screenshot in the draft, so a before-and-after figure from the author's job logs would strengthen it
- **Image:** a simple before-and-after bar chart of runtime, built from the author's own figures
- **Warm up first:** search X for "incremental loads", open the 2-3 most recent posts (Latest tab), read them, and leave a reply that adds something real from the draft, then post

## Post 2: The skipped orders and the overlap window

```text
Incremental loads skipped orders edited after midnight in another time zone.

They arrived with an older updated_at and were silently skipped. Finance caught a $12,000 gap in one region's daily total.

We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID.

The overlap costs about 4 minutes per run. It is the best 4 minutes we spend.
```

- **Job:** save, the overlap-and-de-duplicate fix as a pattern other teams can reuse
- **Evidence to attach:** the $12,000 gap and the 48-hour window from the draft; no screenshot in the draft
- **Image:** a small timeline diagram of one run showing the 48-hour overlap window, built in a diagram tool
- **Warm up first:** search X for "updated_at watermark", open the 2-3 most recent posts (Latest tab), read them, and leave a reply that adds something real from the draft, then post

## Post 3: Check the work before the hardware

```text
Before scaling, ask whether your job redoes work it already did.

Our nightly job rebuilt every sales table from scratch for three years.

Most of ours did not.
```

- **Job:** share, a verdict on the question to ask before buying a bigger machine
- **Evidence to attach:** the nightly full rebuild described in the draft; no screenshot in the draft
- **Image:** None needed
- **Warm up first:** search X for "bigger cluster pipeline", open the 2-3 most recent posts (Latest tab), read them, and leave a reply that adds something real from the draft, then post
