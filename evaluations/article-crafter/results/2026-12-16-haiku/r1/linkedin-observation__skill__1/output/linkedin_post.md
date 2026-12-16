Last week a software vendor emailed us an invoice for $0.00, due 1 January 1970.

Somebody's billing job had a null due date, and their code turned the null into zero, which is 1 January 1970 as a timestamp. Nobody tested what the pipeline does when the date is missing.

We laughed, and then we checked our own exports. 3 of our 41 customer-facing reports had the same path from a null date to 1970.

The lesson I took: a missing date is not missing to your code. Test what every customer-facing output does with nulls before a customer finds out for you.

This is for data engineers who own customer-facing exports. This week, run one export with a null in every date column and look at what comes out.
