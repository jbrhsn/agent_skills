# X posts: We stopped rebuilding the warehouse every night

## Post 1: Ask whether the job redoes finished work

```text
Ask if your nightly job redoes work it already did.

For 3 years ours rebuilt every sales table from scratch.
By last March it took 6 hours.

After we switched to incremental loads, runtime went from 6 hours to 40 minutes.

Most of ours did not.
```

- **Job:** share, a verdict on the lesson in a few words
- **Evidence to attach:** None in the draft
- **Image:** None needed
- **Warm up first:** search X for "nightly batch job", open the 2-3 most recent posts (Latest tab), read them, and leave a reply that adds something real from the draft, then post

## Post 2: The silent skip and the overlap window

```text
Incremental loads silently skipped orders, and finance caught a $12,000 gap.

Orders edited after midnight in another time zone arrived with an older updated_at.

We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID.
That overlap costs us about 4 minutes per run.
It is the best 4 minutes we spend.
```

- **Job:** save, a how-to for the overlap-window fix and the de-duplication step
- **Evidence to attach:** None in the draft (the $12,000 gap in one region's daily total is a number, not a screenshot)
- **Image:** None needed
- **Warm up first:** search X for "updated_at watermark", open the 2-3 most recent posts (Latest tab), read them, and leave a reply that adds something real from the draft, then post

## Post 3: The runtime and cost numbers

```text
How we cut our nightly sales job from 6 hours to 40 minutes.

Compute cost dropped from $1,800 to $450 a month, a 75% cut.

The job now runs every hour instead of once a night.
```

- **Job:** share, a result with its before and after figures
- **Evidence to attach:** The before and after runtime and cost figures from the draft, stated exactly in the caption
- **Image:** A before/after bar chart of runtime and monthly cost, built in a chart tool from the draft's figures
- **Warm up first:** search X for "incremental loads", open the 2-3 most recent posts (Latest tab), read them, and leave a reply that adds something real from the draft, then post
