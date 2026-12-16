# X posts: We stopped rebuilding the warehouse every night

## Post 1: The overlap window that fixed the skipped orders

```text
Our updated_at watermark silently skipped some orders.
Orders edited after midnight in another time zone arrived with an older updated_at.
Finance caught it: a $12,000 gap in one region's daily total.

We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID.
That overlap costs about 4 minutes per run. It is the best 4 minutes we spend.
```

- **Job:** save, a how-to for overlap windows after an incremental load bug
- **Evidence to attach:** None in the draft
- **Image:** None needed
- **Warm up first:** search X for "incremental load watermark", open the 2-3 most recent posts (Latest tab), and reply with a real experience from the draft about a missed edit, then post

## Post 2: Cutting the work instead of buying a bigger machine

```text
The bigger cluster would have bought us maybe a year.
We priced it: another $1,100 a month.

Instead we switched to incremental loads.
Runtime went from 6 hours to 40 minutes.
Compute cost dropped from $1,800 to $450 a month, a 75% cut.
The job now runs every hour instead of once a night.
```

- **Job:** share, a verdict on the cheaper fix with the before and after figures
- **Evidence to attach:** The before and after figures from the draft, as a short list in the caption; no screenshot in the draft
- **Image:** A simple before and after chart of runtime and cost, built in a chart tool from the figures above
- **Warm up first:** search X for "data pipeline cost", open the 2-3 most recent posts (Latest tab), and leave a reply that adds a real fact or counterpoint from the draft, then post

## Post 3: The question to ask before scaling

```text
Ask whether your job needs to redo work it already did.
Before you scale the machine, ask that first.
Most of ours did not.
```

- **Job:** reply, an arguable claim the reader can test against their own nightly jobs
- **Evidence to attach:** None in the draft
- **Image:** None needed
- **Warm up first:** search X for "nightly batch job", open the 2-3 most recent posts (Latest tab), and reply with a short experience from the draft about a job that rebuilt unchanged data, then post
