3 ways to load a warehouse table in a nightly batch pipeline.
Each one comes with a trade-off.

Full rebuild
→ Reload the whole table every night. It suits small dimension tables.
→ The trade-off: cost grows with the table, not with the change.

Append only
→ Add the new rows and touch nothing else. It suits event logs.
→ The trade-off: a late correction to an old row never arrives.

Merge on a business key
→ Update the rows that changed and insert the new ones. It suits orders and customers.
→ The trade-off: it needs a reliable updated_at column and a de-duplication step.

How I choose:
→ Under 1 million rows: I rebuild it.
→ Rows that never change after they are written: I append.
→ Everything else gets a merge.

This is my default for new tables, not a benchmark. I have not measured the three on the same data.
