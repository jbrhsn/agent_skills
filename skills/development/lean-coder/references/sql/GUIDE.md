# SQL and database changes

Identify the engine/version, isolation level, schema, constraints, row counts, and workload before choosing syntax or an optimization. Dialects, CTE execution, upsert semantics, and indexes differ.

## Correctness

### Worked corrections

| Trigger | Incorrect approach | Correction criteria | Discriminating check |
|---|---|---|---|
| Exclusion input may contain null | Use `NOT IN` without deciding null behavior | For the intended anti-match contract, use correlated `NOT EXISTS` or explicit null handling; define outer-null behavior separately | Fixture contains matching, unmatched and null keys on both sides; assert the exact result set |
| Multiple rows tie for latest timestamp | Add `DISTINCT` or order only by timestamp | Define grain and a contract-backed tie-breaker; unknown precedence is a decision to resolve | Duplicate/tied rows with different values yield the agreed surviving record, independent of input order |
| Two writers perform read-then-insert | Assume any transaction prevents duplication | Inspect engine isolation and enforce the invariant at the shared store with suitable constraints/atomic operations | Synchronize two connections at the contested point; assert stored invariant and conflict outcomes |

Define result grain and expected join cardinality. Test duplicate keys, nulls, missing relations, ties, timezone boundaries, and decimal rounding. Do not use DISTINCT to conceal unexplained fan-out. Use deterministic ordering with a stable tie-breaker when pagination, latest-row selection, or top-N depends on order.

Prefer set-based operations when appropriate, while preserving outer-join and filter semantics. Parameterize values; identifiers generally need validated allowlists or dialect-aware quoting. Select explicit columns for stable interfaces. Enforce tenant boundaries and least-privilege access.

For anti-joins, define null semantics explicitly: a nullable `NOT IN` input can yield unknown instead of true. Use a correctly correlated `NOT EXISTS` or explicit null handling when it matches the contract. A filter on the nullable side of an outer join can discard unmatched rows; test that outcome. For running totals and latest-row logic, choose the intended window frame and tie policy rather than relying on dialect defaults. See [PostgreSQL's subquery semantics](https://www.postgresql.org/docs/current/functions-subquery.html) when PostgreSQL is the target.

Read-then-write operations need suitable constraints, transactions, locking, or conditional writes; a transaction alone may not prevent a race at the chosen isolation level. Check conflict handling, affected row counts, deadlocks, and retry semantics. Verify the engine's MERGE/upsert behavior under concurrency.

On a retryable transaction failure, restart the complete logical transaction from a valid state according to the driver's and engine's rules; retrying only its last statement can use invalid or stale state. Keep irreversible external effects out of a transaction that may replay, or coordinate them through the applicable [production failure semantics](../production-grade/GUIDE.md).

## Performance and migrations

Use plans and representative data to examine estimated versus actual rows, scans, indexes, join strategy, sorts, spills, and lock waits. EXPLAIN ANALYZE may execute the statement and side effects; use a safe environment or non-executing plan inspection as appropriate. Do not impose a universal query length or index-every-join rule.

For schema changes, consider table rewrites, lock duration, online index support, defaults, backfill, old/new application compatibility, and rollback or roll-forward. Estimate impact before touching large production tables.

## Verification

Compare full expected results on small fixtures and reconcile counts/totals on representative data. Use database integration tests for constraints, isolation, migrations, and concurrency. Prefer stable performance budgets over brittle exact-plan snapshots. Add [data engineering](../data-engineering/GUIDE.md) for warehouse and pipeline behavior.
