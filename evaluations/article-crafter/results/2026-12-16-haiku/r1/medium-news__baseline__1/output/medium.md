# Tablestore 3.0 shipped yesterday. I ran our nightly job on it.

Tablestore 3.0 was released yesterday, and its release notes promise faster joins on wide tables. We run a nightly sales rollup over 120 million rows, so I tested it the same day.

The setup was one laptop with 8 cores and 32 GB of memory, reading the same Parquet files both times. I ran the rollup 5 times on Tablestore 2.9 and 5 times on 3.0, and took the median of each.

The median went from 214 seconds on 2.9 to 96 seconds on 3.0. That is about 55% less time for the same job.

The release notes say 3.0 pushes filters below the join. Our rollup filters to the last 7 days before it joins, so it gets the full benefit.

One catch: peak memory rose from 9 GB to 14 GB. The test machine had room for that. A 16 GB machine does not, and the job started swapping. If you run this on smaller hosts, check memory before you check speed.

Limits of this test: one query, one dataset, one machine. I did not test writes. I am not making a general claim about Tablestore 3.0 from it. I am reporting what happened to one job we run every night.

To rerun it, the query and the file layout are in our team repo.
