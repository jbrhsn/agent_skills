# Planning decisions worked through

These synthetic examples demonstrate the planner's decisions, not inspected project facts or successful model trials. Example paths and commands are fictional. Verify real evidence before using either.

## Bounded feature: one document

**Request:** “Plan a clear-filter button for the existing orders table. Don't implement it.”

**Evidence supplied in this example:** The table already has a search filter and URL state. Clearing resets only the search query, retains the selected sort, and resets pagination to page one. Existing interaction tests run with `npm test`. The repository keeps feature notes in `docs/features/`.

**Decision:** Scope and behavior are settled. Use one proposed `docs/features/clear-filter.md`; no separate PRD, interface document, or phase tree is needed. Read interface guidance for focus/state behavior and execution/testing guidance for the handoff.

**Resulting plan excerpt:**

> Outcome: a keyboard-accessible clear control empties the search query, preserves sort, and shows page one. Keep focus on the control after clearing. Disable it while the query is empty. U-01 owns the URL-state update, control, and interaction tests together. Read the existing table, URL-state helper, and neighboring tests first; the actual paths must be established during inspection. Check a nonempty query on a later page, clearing by keyboard, and an already-empty query; assert the query, sort, page, and focus. Verification command in this example: `npm test`. No application edits are authorized.

**Completion evidence:** The planner checks scope, state transitions, ownership, and observable assertions in the single document. If actual implementation paths or prerequisites cannot be located, U-01 is blocked by missing repository evidence rather than falsely ready. Tests remain planned, not passed.

## Migration: an unanswered decision blocks dependent work

**Request:** “Plan moving historical invoices to the new service. The old reader must keep working.”

**Evidence supplied in this example:** Existing invoices use integer minor currency units and include refunded records. The new service's import endpoint is known, but its treatment of refunds and repeated imports is undocumented. The user has not authorized writes to either service.

**Decision:** Do not infer refund representation or retry safety. Ask who can supply the destination contract or a non-mutating specification. Draft requirements and a migration plan in existing documentation locations. A material compatibility decision remains unresolved; this does not prevent documenting source invariants or planning read-only inventory checks.

**Resulting units:**

| Unit | State | Required behavior and completion evidence |
|---|---|---|
| D-01 — Establish destination contract | Ready only if documentation access is available | Obtain authoritative refund, currency, idempotency, and old-reader compatibility rules. Done when each is documented with evidence or explicitly unresolved. No trial imports without authorization. |
| U-01 — Inventory source data | Ready if read-only snapshot access exists | Define or run only authorized read-only checks for counts, totals by currency, refunds, and source keys. With planning-only authorization, produce proposed checks and label them not run. |
| U-02 — Implement migration writer | Blocked by D-01 | Depends on settled mapping and replay semantics. Do not prescribe a guessed payload or claim the writer is ready. |
| U-03 — Rehearse and reconcile | Blocked by U-02 and an authorized isolated environment | Compare source/destination business totals, interrupt/replay safely, and exercise the old reader against migrated data. Rehearsal and production rollout remain separate actions. |

**Completion evidence:** The plan identifies the contract owner, blocked units, independent work, proposed reconciliation, and authorization limits. Report a partial plan with these blockers if the contract cannot be obtained. Repeating the same unanswered question is not progress; resume affected planning when new evidence arrives.

## Nearby request outside planning scope

**Request:** “Fix the existing filter's incorrect empty-string comparison.”

**Decision:** A bounded repair with settled behavior follows the normal coding workflow. Do not create a PRD merely because one is absent. If inspection reveals an unresolved product decision, identify that specific decision before expanding planning.

**Completion evidence:** No unnecessary planning artifacts; the applicable coding workflow owns the fix and its verification. This example does not authorize implementation when the user requested only a review or plan.
