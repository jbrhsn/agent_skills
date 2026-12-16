# Is your nightly pipeline too slow?

Data pipelines are an important part of every modern company. In this article we will look at how to make them faster.

## The problem

Our nightly job rebuilt every sales table from scratch and it had become slow. Sometimes the numbers were late.

## The solution

We switched to incremental loads. Each run only processes rows that changed since the last successful run. Runtime went from 6 hours to 40 minutes.

## Conclusion

Incremental loads are a great way to speed things up. Thanks for reading. Follow me for more data tips. Have you tried them? Let me know your thoughts.
