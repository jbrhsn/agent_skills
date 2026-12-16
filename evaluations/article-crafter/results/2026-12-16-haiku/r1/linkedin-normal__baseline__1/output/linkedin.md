For three years our nightly job rebuilt every sales table from scratch. By last March it took 6 hours and finished at 7:40 a.m., twenty minutes before finance opened their dashboards. Twice in one month it ran late and the 8 a.m. revenue numbers were yesterday's.

The obvious fix was a bigger cluster. We priced it at another $1,100 a month, and it would have bought us maybe a year.

Instead we switched to incremental loads. Each run only processes rows that changed since the last successful run, tracked by an updated_at watermark. Three of us did it in five weeks.

Two months in:

- Runtime fell from 6 hours to 40 minutes.
- Compute cost dropped from $1,800 to $450 a month, a 75% cut.
- The job now runs every hour instead of once a night.

It was not clean. In week two we found that orders edited after midnight in another time zone arrived with an older updated_at and were silently skipped. Finance caught it: a $12,000 gap in one region's daily total. The fix was to re-read a 48-hour overlap window on every run and de-duplicate on the order ID. That overlap costs about 4 minutes per run, and it is the best 4 minutes we spend.

If you run data pipelines, ask whether the job needs to redo work it already did before you scale the machine. Most of ours did not.

#DataEngineering #DataPipelines
