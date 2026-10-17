# Product requirements

Use an existing product document or `docs/prd.md` as appropriate. [The template](../assets/prd.template.md) provides a starting shape, not a fixed section count.

Separate observed facts, confirmed constraints, proposed decisions, assumptions, and open questions. Describe the requested scope faithfully; do not silently reduce it to fit a page count or invent a larger product.

## Turn a statement into a requirement

1. Extract the actor/system, trigger, affected data/state, and requested outcome. Done when the original statement's intent is preserved in one identifiable requirement.
2. Identify words without a testable meaning, such as fast, secure, reliable, or easy. Done when each is replaced with an observable property or a specific missing decision.
3. Inspect existing constraints and evidence for that decision. Done when a source is cited or the missing measurement/policy is recorded; use discovery guidance for conflicts.
4. Write setup, action, and expected result for acceptance. Done when an implementer can distinguish a pass from a plausible incorrect implementation without choosing product policy.
5. Label the basis and unresolved work. Done when a proposed value cannot be mistaken for a confirmed constraint and blocked requirements identify a resolver.

## Worked requirement repairs

These are synthetic examples. Numeric values illustrate how to state a proposed target, not defaults to copy into another project.

| Original statement | Missing information / decision | Resulting requirement and evidence |
|---|---|---|
| “Let an account owner export invoices.” | Assume the supplied policy explicitly permits only the owning account | FR-01: an authenticated account owner may export only that account's invoices. Acceptance: account A exports A's fixture records; A's request for B's records is denied and returns no B data. Basis: supplied policy; exact error response belongs to the interface contract. |
| “Search should be fast.” | Workload, environment, metric, threshold, and target owner | NFR-01 proposal: p95 search-response latency at most 400 ms after warmup over a 10-minute run, with 20 concurrent clients and 100,000 fixture records in the named staging environment. Record warmup and measurement tooling before running. Target requires product-owner agreement; no measured result is claimed. |
| “Delete old uploads.” | Retention age, legal holds, restore window, and deletion authority | FR-02 remains unresolved: name the data owner and block destructive implementation. Draft an authorized read-only inventory proposal; do not invent a retention duration or treat a backup as authorization to delete. |

If the requester cannot choose a target, document the proposed baseline/measurement work and its next decision rather than marking an arbitrary number confirmed. If measurements are unavailable, retain the limitation.

## Requirements coverage

Requirements should identify an actor or system, observable behavior, relevant conditions, and a way to verify. For example, a retried import must not duplicate previously committed records; verify by replaying the same batch after an interrupted write. Non-functional targets need a workload, environment, and measurement method; do not invent an SLA and label it confirmed.

Use stable identifiers such as FR-01/NFR-01/CON-01 when other artifacts reference them. Preserve existing IDs and mark removed requirements rather than renumbering referenced entries.

Capture users/jobs, scope and exclusions, external integrations, data ownership, technical constraints, and success criteria. Add meaningful security, reliability, accessibility, performance, cost, and recovery requirements based on project risk. If a target needs user input, record a proposed value and the decision it affects.

Include entities, keys, state transitions, retention, and trust boundaries at the detail needed to avoid incompatible implementations. Schemas or diagrams are useful when they clarify a real contract; avoid speculative exhaustive design.

Open questions name who or what can resolve them, impact, and whether they block implementation. Cross-link only artifacts actually produced, and update links as the document set evolves.

**Done when:** Each in-scope outcome has observable acceptance and a traceable basis, or an explicit unresolved decision with affected work. “Works,” “secure,” and a test command alone are not acceptance results.
