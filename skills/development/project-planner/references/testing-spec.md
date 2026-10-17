# Verification planning

Plan checks that prove behavior and expose realistic failures. Test volume follows risk, not a row quota. Implementation units may require unit, integration, contract, property, device, or end-to-end tests; the name “unit” in a plan does not prescribe a testing level.

## Select evidence from the behavior

1. Start with one requirement or interface outcome. Done when setup, action, and expected observable result are named, not merely a command.
2. Apply the matching rows below. Done when affected boundaries and failure conditions have checks; multiple rows can apply to one operation.
3. Choose the lowest test level that exercises the owning boundary. Done when the check can distinguish the intended behavior from the relevant incorrect behavior. A mock may control timing or errors but cannot prove a real store's commit/replay guarantees.
4. Record environment, fixtures, existing/proposed automation, and owner. Done when unavailable evidence is marked not run and blocks the corresponding completion claim.

| Affected behavior | Required evidence | Insufficient evidence |
|---|---|---|
| Authorization or tenant/account ownership | Allowed and forbidden actors call the owning boundary directly; assert returned data and durable effects | Hidden UI control or a mocked authorization call |
| Parsing, validation, or calculation | Representative valid input, rejected input, and relevant boundary values; assert exact result/error and effects | Only a typical input or only “no exception” |
| Durable writes, retries, or concurrency | Assert committed state at the write boundary; add interrupted-response/replay or competing-attempt checks for affected retry/concurrency paths | Only a response assertion, or a mock called once as proof of durable effects |
| Asynchronous UI or session/resource changes | Control completion order, navigate/change identity, then resolve the earlier work; assert which state may change | A sleep or a test where responses always finish in order |
| Schema/API migration or retained clients | Old and new readers/writers against representative data during the planned sequence; recovery/reconciliation where affected | Fresh installation with only the newest client |
| Accessibility or platform lifecycle | User-level keyboard/focus checks or relevant device/process/permission transitions at their owning boundary | Static markup alone or only a warm launch |
| Performance or operational target | Recorded workload/environment, warmup, duration, metric, target basis, and measured result | “Fast enough,” a local anecdote, or a proposed target labeled measured |

## Worked checks

These synthetic checks specify future evidence; they are not passed results or universal protocol choices.

| Check | Setup and action | Pass condition | Level / status |
|---|---|---|---|
| T-AUTH | Create accounts A/B and B's record; have A call the export boundary with B's ID | Established denied response, no B data returned, persisted state unchanged; A's own export succeeds | Local service integration with two-account fixtures; proposed |
| T-REPLAY | Use the confirmed batch identity contract; interrupt the response after publication, then replay identical input | Sink contains each business key once and reconciles totals; same identity with changed content follows the conflict contract | Real local sink plus controlled fault; not run until available |
| T-STALE | Begin load for item A, switch to B, resolve B, then resolve A | UI still represents B, including pending/error state; A cannot replace it | Interaction test with controlled response order; proposed |

“The API was called once” cannot substitute for T-REPLAY: a process restart or competing caller may still duplicate effects. “A mock returned forbidden” cannot substitute for T-AUTH: the real boundary must enforce the policy.

## Useful test cases

Identify setup/input, action, expected observable outcome, test level/environment, and whether automation exists or is proposed. Include failure, boundary, authorization, concurrency, and recovery cases when relevant. Reuse stable IDs where documents cross-reference them.

For example: interrupt an import after output commits but before acknowledgement, replay the batch, then verify no duplicate business keys and matching totals. This proves more than checking a mock writer was called once.

Use fast deterministic tests for logic and real boundary tests for persistence, protocols, migrations, and lifecycle. Mocks help reproduce faults but cannot establish the external service's contract. Select critical end-to-end journeys rather than duplicating every lower-level test in a slow suite.

## Domain-sensitive evidence

- Web: direct server authorization, cache isolation, request races, keyboard/focus behavior, production rendering when affected.
- Data: grain/quality, duplicate/late input, partial write/restart, schema evolution, repeat backfill, source-to-sink reconciliation.
- Web3: invariant/fuzz tests, privileged versus permissionless access, signature replay, transaction failure/replacement, reorg recovery, pinned fork integration.
- Mobile: process death/backgrounding, denied permissions, offline recovery, storage migration, device/OS differences, release builds.
- Debugging: a reproduction of the original fault, a discriminating causal check, and relevant regression coverage.

Performance checks define workload, environment, warmup, concurrency, metrics, and budget. Security analysis and tests do not replace an independent audit when one is required.

## Integration and release

At milestones, verify completed flows and affected regressions. Reuse still-valid check results; rerun when code, environment, or risk warrants it. Record baseline failures separately.

For substantial release work, use [the release-pass template](../assets/final-test-pass.template.md) as an index of important evidence, cross-system checks, and remaining gaps. Reference authoritative test cases instead of copying all tables. Release-specific checks may have their own IDs and owners; they need not pretend to be unit tests.

Include migration/rollback or roll-forward rehearsals, old/new compatibility, representative data, observability, and recovery where relevant. Distinguish planned, passed, failed, and not-run checks and record the tested revision/environment. Documents containing test cases are not evidence those tests passed.

**Done when:** Every important outcome and affected failure boundary has an observable check or a named evidence gap. A release pass references these checks, records actual versus expected results and candidate/environment, and leaves rollout blocked where required evidence is missing or failed; user-authorized exceptions must name the decision owner.
