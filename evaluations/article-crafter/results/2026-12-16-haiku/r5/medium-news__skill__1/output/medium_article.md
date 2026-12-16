# Tablestore 3.0 shipped yesterday. I ran our nightly job on it.

### Faster on our nightly rollup, but peak memory rose from 9 GB to 14 GB.

Tablestore 3.0 was released yesterday, and its release notes promise faster joins on wide tables. We run a nightly sales rollup over 120 million rows, so I tested it the same day.

## The setup

Setup: one laptop, the same Parquet files, 8 cores, 32 GB of memory. I ran the rollup 5 times on Tablestore 2.9 and 5 times on 3.0 and took the median of each.

## The result

The median went from 214 seconds on 2.9 to 96 seconds on 3.0.

The release notes say 3.0 pushes filters below the join. Our rollup filters to the last 7 days before it joins, so it gets the full benefit.

## The catch is memory

One catch: peak memory rose from 9 GB to 14 GB, and on a 16 GB machine the job started swapping.

If you are deciding whether to upgrade, check peak memory on your own machine before you do.

## What this does not show

Limits: one query, one dataset, one machine. I did not test writes.

To rerun it, the query and the file layout are in our team repo.
