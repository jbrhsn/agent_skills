A free 6-part playbook for moving batch pipelines to incremental loads.

It runs about 40 pages, and each part has the SQL we used.

It is for data engineers who run nightly batch jobs in production.

Last quarter I wrote down how we moved our batch jobs from full rebuilds to incremental loads.

Contents:

1. Finding the jobs that redo work they already did
2. Choosing a watermark column
3. Late-arriving rows and the 48-hour overlap window
4. De-duplicating on a business key
5. Backfills without a second cluster
6. A rollout checklist for week one

Each part has the mistake that taught us the point.

Part 3 covers the $12,000 gap we found in week two.

The examples are SQL on one warehouse. They do not cover streaming sources.

It took 5 weeks to write.

Everything is at https://example.com/incremental-playbook
