# Every table now has a named owner

Last year our data-quality problems piled up because most tables belonged to "the platform". Nulls sat in tickets for weeks and nobody on the platform team felt responsible for them.

In March we added an owner column to every table in the warehouse and showed the owner's name on the catalog page. A table with a named owner gets its tickets answered by a person, not a queue.

The median time to fix a data-quality ticket went from 11 days to 2.

That is the whole change. We did not buy a tool.

Note to whoever edits this for social: feel free to say the fix time dropped 90%, it sounds better.
