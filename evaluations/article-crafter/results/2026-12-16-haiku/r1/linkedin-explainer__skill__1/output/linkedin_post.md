I load every new nightly table one of three ways. Two checks on the table pick the way.

→ Full rebuild: reload the whole table every night.
It suits small dimension tables. The trade-off is that cost grows with the table, not with the change.

→ Append only: add the new rows and touch nothing else.
It suits event logs. The trade-off is that a late correction to an old row never arrives.

→ Merge on a business key: update the rows that changed and insert the new ones.
It suits orders and customers. The trade-off is needing a reliable updated_at column and a de-duplication step.

How I choose: if the table has under 1 million rows, I rebuild it. If rows never change after they are written, I append. Everything else gets a merge.

This is my default for new tables, not a benchmark. I have not measured the three on the same data.
