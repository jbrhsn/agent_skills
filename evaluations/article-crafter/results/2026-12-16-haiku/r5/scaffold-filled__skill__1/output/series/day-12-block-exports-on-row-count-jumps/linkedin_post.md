Day 12 of 100 Days of Data and AI: we dropped one column check to speed up an export.

A bad file reached a customer, and it took us 3 days to find out why.

The customer noticed before we did. That was the part that stung.

Now the export blocks when the row count moves more than 20% from the previous run.

It has stopped 2 bad files since then.

It also blocked one good file during a sale, so someone has to look when it fires.

If you run data exports, add a row-count check to one of them this week and block on it.
