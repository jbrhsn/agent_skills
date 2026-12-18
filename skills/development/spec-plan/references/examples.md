# Worked examples

Three requests showing which branch applies, what gets produced and what proves it is finished. They teach the decisions, not the wording; vary everything else to fit the real request.

Contents: 1 Bounded feature (normal) · 2 Migration with an unresolved decision (edge) · 3 Missing contract (blocked)

## 1. Bounded feature in an existing repo (normal)

**Request:** "Add CSV export to the invoices page of our Django app. Plan it first."

**Branch:** existing repo → `existing-code.md` first (find the invoices view, the existing serializer, test style, verify command). Small tier: ≤ 3 Must FRs, one phase.

**Clarify (one round, 3 questions):** which columns (recommend: the ones the table shows); file encoding for non-ASCII names (recommend UTF-8 with BOM for Excel); row limit for large accounts (recommend streaming, no limit). The user answers "your recommendations".

**Produced:**

- PRD (small shape: §1, §4, §6, §7, §14): `FR-001 · Export visible invoices as CSV` with AC1 (columns and order match the table), AC2 (a name with `é` and a comma round-trips in Excel), AC3 (an empty filter returns a header-only file, not an error). Decisions taken on the user's "go with it" are recorded as assumptions.
- SPEC (small shape): reuse the existing invoice queryset and Python's `csv` module (`D-001`, agent default); streaming response.
- Plan: `phase-01-csv-export.md` with `U01 · Streaming CSV endpoint` (covers FR-001, tests cite AC1-AC3) and `U02 · Export button and empty state` (depends on U01).

**Done when:** `check_plan.py` reports 0 errors, `--next` shows U01 only, and the user approved each of the three summaries.

## 2. Data migration with an unresolved decision (edge)

**Request:** "Plan moving our orders from MongoDB to Postgres. Refunds are messy."

**Branch:** existing repo, medium tier. Mapping the codebase shows refunds are stored two ways (embedded array and a separate collection). That changes the data model, so it is blocking.

**Clarify:** ask which refund representation is authoritative, and whether money is stored in cents or as decimals. The user knows the money format (cents) but not the refund rule: "finance owns that, ask Priya".

**Produced:**

- PRD: `NFR-001 · Reconciliation` (order count and per-currency totals match before and after); `Q-001` "Which refund record is authoritative?", blocking, owner Priya, default *none assumed*.
- SPEC: schema for orders and line items is decided; the refunds table is sketched with both candidate shapes in §16 Risks rather than chosen.
- Plan: `U01 · Inventory and reconciliation script` and `U02 · Orders and line-items schema` are `todo`; `U03 · Refund mapping` is `blocked: Q-001 (refund authority, owner Priya)`; `U04 · Backfill and cutover` depends on U02 and U03.

**Done when:** checker green; `--next` lists U01 and U02; the report to the user names Q-001, its owner, and the units waiting on it. A guessed refund rule here would silently corrupt totals, which is why the unit stays blocked.

## 3. Request that depends on a missing contract (blocked)

**Request:** "Plan the integration with the partner's new shipping API. Docs aren't out yet."

**Branch:** no API contract exists, so endpoints, payloads and failure modes cannot be designed. Firm rule 3 applies: plan around the unknown instead of inventing it.

**Produced:**

- PRD: the product behaviour ("a shipment is booked when an order is paid", ACs written at the user-visible level) plus `Q-001` "Partner API contract", blocking, owner the partner.
- SPEC: an adapter boundary (`ShippingProvider` interface owned by us) and a fake for tests, decided now; §7 Interfaces for the partner says "N/A until the contract is published (Q-001)".
- Plan: `U01 · Shipping adapter interface and fake` and `U02 · Book shipment on payment (against the fake)` are `todo`; `U03 · Partner adapter` is `blocked: Q-001 (partner contract)`.

**Done when:** the user sees which work can start now and what unblocks the rest. Do not invent endpoints, field names or retry semantics for the partner; a plan built on them would need rewriting and could ship wrong assumptions as facts.
