# Scala and Spark

Read the job, schemas, Spark/Scala versions, cluster configuration, and sink contract before changing execution. Use [data engineering](../data-engineering/GUIDE.md) for grain, replay, backfill, and quality guarantees.

## Transformations

### Worked corrections

| Trigger | Incorrect approach | Correction criteria | Discriminating check |
|---|---|---|---|
| Latest version per business key is required | `dropDuplicates(key)` chooses a survivor | Use the source's explicit version ordering and tie policy; preserve delete semantics | Shuffle tied/late fixture input and compare exact surviving values and deleted keys |
| A partition makes external writes | Assume each task executes once | Use the sink's durable replay identity and lifecycle; task retry/speculation must not duplicate the promised effect | Repeat a controlled partition attempt against the local sink and inspect persisted keys/totals |
| A diagnostic action reruns lazy work | Call another action and assume it only inspects cached results | Trace whether lineage and external effects execute again; use supported bounded inspection | Count controlled sink effects across actions; do not infer production safety from a transformation-only fixture |

Prefer built-in SQL/DataFrame expressions when they express the semantics and allow optimizer visibility. Use UDFs or lower-level APIs when justified; test their null, serialization, and performance behavior. Keep transformations separable from reads/writes but test all three boundaries.

Choose explicit schemas and deterministic tie-breakers for deduplication/latest-event logic. Verify join cardinality, null behavior, timezone conversions, and decimals. Do not treat success of a Spark action as proof of data correctness.

Do not use `dropDuplicates` or unordered aggregation to select an arbitrary surviving version when the contract requires the latest record. Express the business ordering and tie policy explicitly. Check ANSI/cast behavior and session timezone for the deployed Spark version; an upgrade can change whether malformed data fails or is coerced.

## Execution

Inspect the physical plan and runtime metrics for skew, shuffle, spills, partition pruning, and task imbalance. Broadcast only when the build side fits executor memory under realistic concurrency. Cache reused expensive computations when measurements justify the memory cost, and unpersist when no longer needed; there is no universal cache-count limit.

Avoid collecting unbounded data on the driver. Partition and file sizes should fit workload, storage, and downstream access; indiscriminate repartitioning or coalesce(1) can create bottlenecks. Bound external calls from partitions and account for task retries/speculative execution duplicating side effects.

Treat transformations as lazy: diagnostic actions may execute the lineage again, including side effects. Create executor-side clients with deliberate lifecycle/cleanup rather than capturing driver connections in closures. For Scala changes outside DataFrames, preserve the project's resource and execution-context conventions; do not block its async execution context with long-running I/O.

## Streaming and verification

Match watermarks, state retention, output mode, and checkpoint compatibility to late-data semantics. Test restarts and failures around sink commits. `foreachBatch` provides at-least-once writes by default; enforce the sink's deduplication/transaction contract when stronger effects are required. If using batch IDs for deduplication, define their scope across checkpoint replacement and new queries. Start from [Spark's streaming guide](https://spark.apache.org/docs/latest/streaming/apis-on-dataframes-and-datasets.html), then use the documentation for the deployed version before choosing APIs or checkpoint-compatible changes.

Use local Spark fixtures for transform semantics plus integration tests for source/sink, replay, and publication. Cluster performance requires representative volume, skew, and configuration. Redact sensitive rows from logs and inspection output.
