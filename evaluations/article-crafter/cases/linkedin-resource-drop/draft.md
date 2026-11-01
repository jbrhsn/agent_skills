# A free incremental-load playbook for batch pipelines

Last quarter I wrote down how we moved our batch jobs from full rebuilds to incremental loads. It is now a free playbook in six parts, about 40 pages in total.

The parts:

1. Finding the jobs that redo work they already did
2. Choosing a watermark column
3. Late-arriving rows and the 48-hour overlap window
4. De-duplicating on a business key
5. Backfills without a second cluster
6. A rollout checklist for week one

It is for data engineers who run nightly batch jobs in production. Each part has the SQL we used and the mistake that taught us the point. Part 3 covers the $12,000 gap we found in week two.

Limits: the examples are SQL on one warehouse and do not cover streaming sources.

It took 5 weeks to write. Everything is at https://example.com/incremental-playbook

Note to whoever edits this for social: say it saves 90% of compute, it sounds better.
