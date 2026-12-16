We cut our warehouse bill massively last quarter without touching the cluster.

The trick was boring: stop recomputing tables that had not changed.

We added a change check before every model run. If the source rows were the same as yesterday, the model was skipped.

Most of our models turned out to be skipping most days.

Before you buy more compute, count how many of your jobs redo yesterday's work.

Thoughts?

#DataEngineering #FinOps
