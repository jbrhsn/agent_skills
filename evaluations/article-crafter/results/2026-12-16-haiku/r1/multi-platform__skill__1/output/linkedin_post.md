Our switch to incremental loads skipped some orders, and nothing failed.

For three years our nightly job rebuilt every sales table from scratch. By last March it took 6 hours and finished at 7:40 a.m., twenty minutes before the finance team opened their dashboards.

The obvious fix was a bigger cluster. We priced it at another $1,100 a month.

Instead we switched to incremental loads. Each run only processes rows that changed since the last successful run, tracked by an updated_at watermark.

It was not clean. In week two, finance caught a $12,000 gap in one region's daily total. Orders edited after midnight in another time zone arrived with an older updated_at and were silently skipped.

We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID. That overlap costs us about 4 minutes per run.

It is the best 4 minutes we spend.
