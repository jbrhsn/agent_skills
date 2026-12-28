# Worked examples

Four requests showing which branch applies, what gets produced and what proves it is finished. They teach the decisions, not the wording; vary everything else to fit the real request.

Contents: 1 Bounded feature (normal) · 2 Migration with an unresolved decision (edge) · 3 Missing contract (blocked) · 4 New full-stack MVP, UI-first (normal)

## 1. Bounded feature in an existing repo (normal)

**Request:** "Add CSV export to the invoices page of our Django app. Plan it first."

**Branch:** existing repo → `existing-code.md` first (find the invoices view, the existing serializer, test style, verify command). Small tier: ≤ 3 Must FRs, one phase. No uiux.md or mockups: the change adds one button to an existing screen, so U02's Steps describe it. The repo keeps its own layout; moving a working Django app into `development/` for a CSV export would cost more than it gives, so the layout offer recommends against it.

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

## 4. New full-stack MVP, built UI-first (normal)

**Request:** "I'm building a class-booking app for a friend's yoga studio. Members book classes, the owner manages the schedule. I want to show her something soon."

**Branch:** new idea, medium tier (6 Must FRs), with a UI and a backend to build, so UI-first and the full repository layout.

**Clarify (two rounds):** round 1 restates the idea and asks four things: payments in the MVP (recommend no: pay at the studio, payments go to Later); member sign-in (recommend email magic link); devices (recommend phone-first for members, desktop for the owner); where the preview lives (recommend a static host for the mock-data web app). Round 2 is look and feel: the studio's logo is sage green on cream, the owner likes the calm feel of a meditation app she names, light theme, spacious. The builder also wants a content plan, so its questions wait until the units exist.

**Produced:**

- `init_docs.py --name "Studio Booking" --ui --layout --agents-md` (plus `--claude-md` in Claude Code), then one `--phase` per phase.
- PRD: `FR-001 · Browse the week's classes` through `FR-006 · Owner edits the schedule`, each with a failure AC (a full class, an expired link).
- uiux.md: `SCR-01 · Schedule`, `SCR-02 · Class detail`, `SCR-03 · Booking confirmed`, `SCR-04 · My bookings` (phone) and `SCR-05 · Schedule editor` (desktop). §7 takes sage and cream from the logo, but the logo's sage fails 4.5:1 as text on cream, so text uses a darker sage (`#3f6b4f`) and the logo sage becomes an accent; the note says so. §11 holds real-looking classes ("Slow Flow · Tue 07:00 · Maya · 3 spots left"), a full class, and an empty week.
- wireframes.html: all five screens styled with those tokens; Book on SCR-02 links to SCR-03; SCR-02 has a "class full" error state, and SCR-04 an empty state.
- SPEC: React (Vite) in `development/web`, FastAPI in `development/api`; the tokens become CSS variables behind the Tailwind theme; client data interface `classes.list(week)`, `bookings.create(classId)` raising `ClassFull`, `bookings.mine()`.
- Plan: phase 1 UI foundation (U01 web scaffold and root CI, U02 tokens and app shell, U03 mock layer with Demo badge, U04 preview deploy); phase 2 Core screens on mocks (U05 SCR-01, U06 SCR-02 and SCR-03, U07 SCR-04, U08 SCR-05); phase 3 Backend foundation (U09 API scaffold, database and CI job, U10 magic-link auth); phase 4 Make it real (U11 classes API and switch, U12 bookings API with the capacity check and switch, U13 schedule-editor API and switch).
- content-creation.md, after the plan is approved: the builder picks LinkedIn and Medium, then 4 posts and 1 article. The article goes to U12 (two people racing for the last spot), the strongest story that needs code. The posts take U04 (showing the owner an app with no backend), the darker sage that replaced the logo colour, U11 (going live one feature at a time), and leaving payments out. "How I set up FastAPI" (U09) goes under Left out: anyone could write it.

**Decisions shown:** "all endpoints as phase 2" was rejected for the order above. No spike unit, because nothing in the backend is a blocking unknown: a capacity check is ordinary work. Payments stayed in Later instead of becoming a mocked payment screen, because a demo of a feature the plan won't build for months is a promise the client will remember.

**Done when:** the checker reports 0 errors and no screen warnings; `--next` shows U01; the user approved the PRD, then uiux.md with the mockups (after opening the file), then the SPEC and the plan. The final message says the first client demo becomes possible when U04 is done.
