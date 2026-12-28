# Writing the development plan

The plan turns the PRD and SPEC into **phases** (one file each) containing **units of work** with explicit dependencies, steps, tests and a verify command. It serves both developers and coding agents. Templates: `assets/phase.md`, `assets/plan-README.md`.

Contents: 1 Size tiers · 2 Phases (UI-first, the mock layer) · 3 Units · 4 Dependencies · 5 Tests · 6 Unit format · 7 Worked example · 8 Validation

## 1. Size tiers

Estimate at intake, confirm after the PRD.

| Tier | Signals | Plan shape |
|---|---|---|
| Small | One feature or change, ≤ 3 Must FRs, existing stack | 1 phase file, 2-6 units |
| Medium | New product MVP, 4-15 Must FRs, one deployable | 3-5 phases, 8-30 units |
| Large | Multiple deployables, teams or releases, > 15 Must FRs | 5+ phases grouped by release; split the PRD per release if it passes ~40 FRs |

If a plan exceeds ~40 units, stop and ask the user to cut MVP scope or split into releases. Big plans go stale before they finish.

## 2. Phases

A phase is a **demoable increment**: when its units are done, something new works end to end and can be shown or deployed. File names: `docs/plan/phase-01-ui-foundation.md`, `phase-02-core-screens.md`, … Phase numbers order execution. Each phase file starts with a **Goal** and **Exit criteria** (observable, demoable).

### UI-first (default when the product has a UI and a backend to build)

Build the frontend first against mock data and mock functions, then the backend. The maintainer's reasons, in order:

- **Something to show from phase 1.** The builder can demo the product to a client or put it in a portfolio while the backend doesn't exist yet. A clickable app beats a document in every client conversation.
- **Cheap changes.** Client feedback on screens arrives before a backend has been built around the wrong ones.
- **Momentum.** Visible progress in the first two phases keeps a solo builder going; weeks of invisible plumbing is where side projects die.
- **The mock becomes the test fake.** The mock adapter is reused by the frontend tests for good.

Default sequence (adapt; skip what doesn't apply):

1. **UI foundation**: frontend scaffold in `development/web` (check whether an available skill scaffolds projects for this stack; if so, use it with `development/` as the target folder, else use the framework's official starter), root CI, design tokens from uiux.md §7, app shell and navigation, the mock layer (§2.1) with a "Demo data" badge, preview deploy. Exit: the shell with sample data is live at a shareable URL.
2. **Core screens on mocks**: the primary flow's screens, fully interactive against mock functions, with every state from uiux.md (the mock can simulate slow and failing calls). Exit: the client can be walked through the whole primary flow on the preview URL.
3. **Backend foundation**: API scaffold in `development/api`, database and migrations, auth, its CI job. Exit: the API's health check runs on staging.
4. **Make it real**: one unit per feature that builds its endpoints and data, then switches that feature's service from the mock adapter to the HTTP one. Exit: the primary flow works end to end on staging with real data.
5. **Remaining Must, then Should FRs**: screens on mocks first where their backend isn't ready, straight through where it is.
6. **Hardening**: NFRs (performance, security review, observability, accessibility), edge cases, docs.
7. **Launch**: production deploy with mock mode off and no Demo badge, data migration, monitoring and alerts, rollback rehearsal.

Slices stay vertical. In phases 1-2 a unit runs screen → service → mock adapter; in phase 4 a unit makes one feature real, from endpoint to the adapter switch. Never plan "all screens, then all endpoints, then all tables".

When not to put the UI first:

- **The biggest risk is in the backend** (LLM output quality, a partner API, contract security, a hard performance NFR): keep UI-first, but add a spike unit to phase 1 that depends on nothing and runs beside the UI work. Learning in phase 4 that the core idea doesn't work would waste the screens built for it.
- **No UI** (API, CLI, library, pipeline, contracts only): use the backend-first sequence below.
- **An existing product whose backend already serves the feature**: build the new screens against the real API, and mock only the endpoints that don't exist yet.
- **The user prefers backend-first**: follow them, and record it as a decision.

Backend-first sequence: **Foundation** (scaffold, config, CI, health endpoint, deploy to staging) → **Core flow** (the Must FRs of the primary journey as vertical slices) → **Remaining Must, then Should FRs** → **Hardening** → **Launch**.

### 2.1 The mock layer

- Screens never call `fetch` directly. Each feature has one service module (for example `development/web/src/features/bookings/api.ts`) exporting typed functions and errors. SPEC §7 "Client data interface" defines these before phase 1; that is the contract the backend later implements.
- Two adapters implement each service: **mock** (in-memory records from uiux.md §11, a small delay, failures you can switch on) and **http** (the real API, written in the make-it-real phase). An environment variable picks the adapter, per feature, so features go live one at a time.
- One set of service tests runs against both adapters, so the mock can't promise anything the API won't deliver. Drifting mocks are the main way frontend-first goes wrong.
- Prefer this plain adapter to a network-mocking library: no new dependency, and the mock adapter is also the test fake. Use network-level mocking (MSW) when the API contract already exists as OpenAPI and the frontend should call real URLs from the start.
- Mock-mode builds show a small "Demo data" badge, so a client never mistakes the demo for the finished product.

## 3. Units

A unit is the smallest piece of work that is **independently testable and mergeable**:

- One agent session or one PR (roughly half a day of human work).
- A vertical slice where possible: a user-visible behaviour, not "all models" then "all endpoints". Under UI-first the slice is screen → service → mock first, and a later unit makes that feature real.
- ≤ ~8 steps and ≤ ~10 files. Bigger: split it. Trivial (one-line config): merge into a neighbour.
- Delivers at least one AC or screen, or is an **enabler** (scaffold, CI, schema) that later units depend on.
- IDs are global across phases: `U01`, `U02`, … (three digits beyond 99). Never renumber; a removed unit gets status `dropped`.

Statuses: `todo`, `in-progress`, `blocked` (add the reason on the Status line, such as `blocked: needs U12`; set it back to `todo` when the reason is gone, because only `todo` units are offered as ready), `done`, `dropped`.

## 4. Dependencies

- `Depends on` lists units that must be **done** before this one starts. `none` if independent.
- A dependency means a real technical or logical prerequisite (needs its code, schema, API or data), not "it came earlier".
- A unit may depend only on units in its own or an earlier phase. Never later.
- No cycles. Prefer wide and shallow graphs: independent units can run in parallel (different agents or worktrees).
- If two units edit the same files, either make one depend on the other or merge them, to avoid conflicts.

## 5. Tests

- Each AC of a covered FR becomes at least one test, written as the AC with its ID: `FR-003/AC2: Given …, when …, then …`.
- Add unit-level tests for non-trivial logic (`unit: rounding of totals to 2 decimals`), and an integration or e2e test when the unit completes a flow.
- NFR units name their measurement (`NFR-002: k6 p95 ≤ 300 ms at 50 rps on staging`).
- Write tests first when practical: they encode the AC before the implementation.
- **Verify** is the exact command(s) that prove the unit works, runnable from the repo root as written: the project's own full check from SPEC §13, plus any targeted test or e2e run. With code under `development/`, point each command at its app: `pnpm --dir development/web lint && pnpm --dir development/web typecheck && pnpm --dir development/web test`, or `uv run --directory development/api ruff check && uv run --directory development/api pytest`. Never cite a path inside an installed skill folder; it does not exist in the target repo. If the project has no single check command yet, add an early unit that creates one.

## 6. Unit format (parsed by `check_plan.py`)

````markdown
### U07 · Reset password by email

- **Status:** todo
- **Depends on:** U03, U05
- **Covers:** FR-003, NFR-004, SCR-05
- **Goal:** A user can reset a forgotten password through a single-use emailed link.

**Steps**
1. Add `password_resets` table (token hash, user id, expiry, used_at) with migration.
2. `POST /auth/reset-requests`: rate-limited; always returns 202.
3. `POST /auth/resets`: verifies token, sets the new password, marks the token used.
4. Email template and sending through the mailer adapter.
5. Reset page with both forms and error states.

**Files**
- `development/api/src/app/features/auth/reset.py` (new)
- `development/api/migrations/0004_password_resets.sql` (new)
- `development/web/src/features/auth/ResetPassword.tsx` (new)

**Tests**
- [ ] FR-003/AC1: Given a registered email, when a reset is requested, then one email with a link valid for 30 min is sent.
- [ ] FR-003/AC2: Given an expired or used link, when it is opened, then an error shows with a "send new link" action.
- [ ] FR-003/AC3: Given an unregistered email, when a reset is requested, then the response equals the registered case.
- [ ] NFR-004: Given 6 requests in 1 minute for one email, when the 6th arrives, then it returns 429.

**Verify**
```bash
uv run --directory development/api ruff check && uv run --directory development/api pytest tests/test_reset.py && pnpm --dir development/web test
```

**Done when**
- All tests above pass and verify is green.
- Status set to `done` and `check_plan.py --write` run.
````

Rules for the parser: the heading is `### U## · Title` (the checker also accepts `:`, `—` or `-` as the separator, and the same for `### FR-### · Title` in the PRD; use `·` for consistency); the field lines are bullets with bold labels exactly as above; the sections are bold labels on their own line (`**Steps**`, `**Files**`, `**Tests**`, `**Verify**`, `**Done when**`). `Covers` lists requirement IDs and, when the unit builds or changes a screen, its `SCR-##` IDs from uiux.md; the checker errors on an unknown screen and warns about screens no unit covers. Keep Files to paths you are reasonably sure of; mark guesses `(likely)`.

## 7. Worked example (small feature, existing repo)

```
docs/plan/phase-01-password-reset.md
  Goal: users can recover accounts without support. Exit: reset flow works on staging.
  U01 · Reset token storage        Depends on: none   Covers: FR-003 (enabler for U02, U03)
  U02 · Reset request endpoint      Depends on: U01    Covers: FR-003, NFR-004
  U03 · Reset completion + page     Depends on: U01    Covers: FR-003
  U04 · E2E test of the full flow   Depends on: U02, U03  Covers: FR-003
```

U02 and U03 can run in parallel once U01 is done. `check_plan.py --next` reports exactly that. For a migration with an unresolved decision and a plan blocked on a missing contract, see `examples.md`.

## 8. Validation

Run `scripts/check_plan.py` until it reports 0 errors (if it keeps failing on something only the user can settle, ask), then `--write` to refresh `docs/plan/README.md` (status table, progress, dependency graph, ready units). Warnings are judgment calls: fix them or state in the unit why they don't apply.
