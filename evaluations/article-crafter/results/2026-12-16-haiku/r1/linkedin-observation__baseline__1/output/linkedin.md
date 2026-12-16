# LinkedIn post

Last week a software vendor emailed us an invoice. It said: "Your invoice for March is $0.00. Payment due: 01/01/1970."

Somebody's billing job had a null due date. Their code turned the null into zero, and zero as a timestamp is 1 January 1970. Nobody had tested what the pipeline does when the date is missing.

We laughed, then checked our own exports. 3 of our 41 customer-facing reports had the same path from a null date to 1970.

The lesson I took: a missing date is not missing to your code. Unless you decide otherwise, it becomes a value that looks valid. Test what every customer-facing output does with nulls before a customer finds out for you.

If you own customer-facing exports, run one this week with a null in every date column and look at what comes out.
