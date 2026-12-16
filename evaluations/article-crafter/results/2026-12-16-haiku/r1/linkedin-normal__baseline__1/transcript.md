# linkedin-normal (baseline, trial 1)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**

I adapted draft.md for LinkedIn and saved the post to <work>/2026-12-16-haiku/r1/ws/w7abfc162/linkedin.md.

The post, ready to paste:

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

Notes:
- I did not use the draft's note to round the savings up to 90%. The draft's own figures give 75% ($1,800 to $450), so the post keeps 75%.
- The post follows voice.md: plain tone, no exclamation marks, no emojis, no banned words, and no question as the opening line.
- The Google Drive connector needs authorization in claude.ai connector settings, but this task did not use it.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/w7abfc162.txt
Bash: cd <work>/2026-12-16-haiku/r1/ws/w7abfc162 && find . -maxdepth 3 -not -path '*/.git*' | head -100
Read: <work>/2026-12-16-haiku/r1/ws/w7abfc162/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/w7abfc162/voice.md
Write: <work>/2026-12-16-haiku/r1/ws/w7abfc162/linkedin.md
```
