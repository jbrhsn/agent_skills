# X posts: We stopped rebuilding the warehouse every night

## Post 1: the result

```text
6 hours to 40 minutes, and no bigger cluster.

Our nightly warehouse rebuild finished 20 minutes before finance opened their dashboards.

We stopped rebuilding every table. Each run now processes only rows changed since the last successful run.

Compute cost: $1,800 to $450 a month.
```

- **Job:** follow, the 6-hours-to-40-minutes result
- **Evidence to attach:** None in the draft
- **Image:** None needed
- **Warm up first:** search X for "incremental loads", open the 2-3 most recent posts (Latest tab), read them, and reply with something real from the draft, then post.

## Post 2: the bug

```text
We learned a lot about data pipelines this year.

Finance found a $12,000 gap in one region's daily total.

Late edits were skipped. Thoughts?
```

- **Job:** share, the silent bug
- **Evidence to attach:** None in the draft
- **Image:** None needed
- **Warm up first:** search X for "data pipeline bugs", open the 2-3 most recent posts (Latest tab), read them, and reply with something real from the draft, then post.

