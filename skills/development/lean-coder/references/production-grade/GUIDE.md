# Production readiness

Select concerns affected by the change and actual operational risk. Libraries, CLIs, mobile apps, pipelines, and services need different contracts. Do not add infrastructure simply to complete this guide.

## Decide before changing failure behavior

Identify the protected invariant, durable owner, external effects, and existing replay contract. Inspect the actual datastore/client guarantees; names such as transaction, idempotency key, or cancellation are not evidence by themselves. Apply only triggered rows.

| Observed condition | Required decision / permitted action | Evidence or blocker |
|---|---|---|
| Invalid input or forbidden actor | Return the established error without repeating the unchanged request | Assert no forbidden output/effect; changed input or renewed authority is a new action, not an automatic retry |
| Transient failure known to occur before any effect | Retry only within the declared safe-replay policy and operation budget | Establish non-commit from the owning contract, not from missing acknowledgment |
| Outcome unknown and durable replay guarantee exists | Reuse the same identity and payload within its valid scope/window | Test commit-before-response-loss and replay against durable state; reject changed payload per contract |
| Outcome unknown and status/reconciliation is authoritative | Resolve status using operation identity before choosing recovery | A stale/not-yet-visible read does not prove non-commit; respect in-flight semantics |
| Outcome unknown with neither guarantee | Stop blind replay and report the missing contract/owner | Block affected retry implementation or recovery; do not guess the remote outcome |
| Multiple workers can change the same invariant | Enforce it at the shared owner using suitable constraints, conditional updates or transactions | Controlled competing attempts and stored-state assertions; an in-process lock alone is insufficient |
| Local commit plus external publication | Identify the interruption window and reuse the project's durable delivery/reconciliation design | Test interruption between effects and repeated delivery; absent guarantees block completion claims |

For a retrying operation, record the owning layer, concrete maximum attempts or total deadline, per-attempt timeout, cancellation, and terminal result before implementation. Reuse configured limits; if missing, label proposed values with their rationale rather than inventing a universal retry count. Exhaustion returns the established failure/unknown-outcome result and evidence for follow-up; it does not create a new identity to bypass deduplication.

**Worked case:** A payment request times out after the service may have committed. If the service contract durably matches identity and payload, repeat that same operation within its supported window; if only authoritative status exists, reconcile first. If neither is known, do not construct another payment. The completion check observes the ledger effect, including response loss, not only the HTTP response. This synthetic example does not authorize live payment calls.

## Boundaries and failure semantics

Define valid inputs, ownership, authorization, and observable errors. Keep secrets and personal data out of logs and client error details. Distinguish validation, conflicts, transient failures, and defects. Handle or propagate errors with actionable context; avoid duplicate logging unless layers add distinct operational value.

For a changed trust boundary, identify the protected data or action, who can supply inputs, and where permission and input limits are enforced. Trace a plausible unauthorized or malformed request through that path and verify rejection at the owning boundary. Expand into a broader threat analysis only when the change warrants it.

Use deadlines, bounded concurrency, queue limits, and cancellation where work can consume unbounded resources. Retry transient failures only when replay is safe, with bounded attempts and backoff/jitter as appropriate. A timed-out write may already have committed; follow the decision table rather than assuming failure. An idempotency key needs durable enforcement, scope, payload matching, and expiry semantics, not just a header.

Protect invariants with datastore constraints, transactions, conditional updates, or synchronization. An in-process lock does not coordinate separate workers. Atomic file replacement depends on filesystem guarantees; durability may require additional sync and recovery handling.

When one operation commits local data and calls another system, identify the failure window between those effects. A local transaction cannot atomically cover an unrelated service. Use an existing durable publication/reconciliation mechanism, or justify an outbox and idempotent consumer when the contract needs them. Test commit-before-acknowledgment and repeated delivery; compensating actions need their own failure and replay semantics.

Place retry ownership at a defined layer and respect the total operation deadline; nested retries can multiply attempts and overload a failing dependency. Do not retry validation or authorization failures unchanged. Cancellation stops local work where supported but does not prove a remote write was undone; resolve ambiguous outcomes through the established replay/reconciliation contract before restarting.

For new throughput-sensitive paths, establish expected input size, arrival rate, concurrency, latency target, and memory/connection limits before choosing an implementation. Use available requirements or measurements; label unknowns and assumptions. Choose bounded work and a way to measure capacity before adding caches, queues, or distributed infrastructure. State what happens when a limit is reached: reject, defer, or apply backpressure according to the contract.

## Operability and recovery

Choose useful signals: error rate, tail latency, queue age, data freshness, job completion, or crash-free sessions. Include correlation IDs, actionable errors, and bounded metric cardinality. Redact before emission. Alerts should connect to an owner and recovery action.

For long-running processes, plan bounded shutdown and recovery of interrupted work. Distinguish readiness from liveness; avoid restarting every instance because a shared dependency is down. Document safe configuration examples and validate required settings at the point their lifecycle requires.

For durable data changes, cover schema compatibility, concurrent old/new versions, migration locks/runtime, resumability, backup/restore, and reconciliation. Use expand/migrate/contract where rolling upgrades require it. Rolling back code may not undo data changes; describe roll-forward recovery when rollback is unsafe.

If adding a cache, distinguish an expendable optimization from an authoritative store. Define key isolation, expiry/invalidation, capacity, concurrent misses, and behavior when the cache is unavailable. A cache failure should follow the service contract rather than silently serving unauthorized or indefinitely stale data.

## Supply chain and release

Follow ecosystem reproducibility practices: application lockfiles, pinned build tools or image digests where needed, compatible ranges for reusable libraries where appropriate. Evaluate dependencies for maintenance and security rather than size thresholds.

Identify the release artifact/configuration, supported environments, smoke checks, monitoring, and recovery conditions. Rehearse high-impact migrations on representative nonproduction data. Deployment and external mutations still follow user authorization.

Use repository checks and representative integration tests. Add load, fault, concurrency, migration, or recovery tests when those properties are affected. Compare performance against an explicit workload and target; label proposed targets as assumptions. Report untested properties and target-environment checks. A checklist is a way to find gaps, not a production-readiness certificate.
