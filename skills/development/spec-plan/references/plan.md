# Writing the development plan

The plan turns the PRD and SPEC into **phases** (one file each) containing **units of work** with explicit dependencies, steps, tests and a verify command. It serves both developers and coding agents. Templates: `assets/phase.md`, `assets/plan-README.md`.

Contents: 1 Size tiers · 2 Phases · 3 Units · 4 Dependencies · 5 Tests · 6 Unit format · 7 Worked example · 8 Validation

## 1. Size tiers

Estimate at intake, confirm after the PRD.

| Tier | Signals | Plan shape |
|---|---|---|
| Small | One feature or change, ≤ 3 Must FRs, existing stack | 1 phase file, 2-6 units |
| Medium | New product MVP, 4-15 Must FRs, one deployable | 3-5 phases, 8-30 units |
| Large | Multiple deployables, teams or releases, > 15 Must FRs | 5+ phases grouped by release; split the PRD per release if it passes ~40 FRs |

If a plan exceeds ~40 units, stop and ask the user to cut MVP scope or split into releases. Big plans go stale before they finish.

## 2. Phases

A phase is a **demoable increment**: when its units are done, something new works end to end and can be shown or deployed.

Default sequence (adapt; skip what doesn't apply):

1. **Foundation**: repo scaffold (when the `lean-code` skill is installed, load it and use its scaffold script; its Verify command then becomes the project's own check), config, CI, health endpoint, deploy pipeline to staging. Exit: empty app deploys and CI is green.
2. **Core (MVP) flow**: the Must FRs of the primary user journey as thin vertical slices (UI → API → data). Exit: primary flow works on staging.
3. **Remaining Must, then Should FRs**, grouped by capability.
4. **Hardening**: NFRs (performance, security review, observability, accessibility), edge cases, docs.
5. **Launch**: production deploy, data migration, monitoring and alerts, rollback rehearsal.

Each phase file starts with a **Goal** and **Exit criteria** (observable, demoable). File names: `docs/plan/phase-01-foundation.md`, `phase-02-core-flow.md`, … Phase numbers order execution.

## 3. Units

A unit is the smallest piece of work that is **independently testable and mergeable**:

- One agent session or one PR (roughly half a day of human work).
- A vertical slice where possible: a user-visible behaviour, not "all models" then "all endpoints".
- ≤ ~8 steps and ≤ ~10 files. Bigger: split it. Trivial (one-line config): merge into a neighbour.
- Delivers at least one AC, or is an **enabler** (scaffold, CI, schema) that later units depend on.
- IDs are global across phases: `U01`, `U02`, … (three digits beyond 99). Never renumber; a removed unit gets status `dropped`.

Statuses: `todo`, `in-progress`, `blocked` (add the reason on the Status line), `done`, `dropped`.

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
- **Verify** is the exact command(s) that prove the unit works, runnable from the repo root as written: the project's own full check from SPEC §13 (for example `uv run ruff check && uv run pytest`, or `pnpm lint && pnpm typecheck && pnpm test`), plus any targeted test or e2e run. Never cite a path inside an installed skill folder; it does not exist in the target repo. If the project has no single check command yet, add an early unit that creates one.

## 6. Unit format (parsed by `check_plan.py`)

````markdown
### U07 · Reset password by email

- **Status:** todo
- **Depends on:** U03, U05
- **Covers:** FR-003, NFR-004
- **Goal:** A user can reset a forgotten password through a single-use emailed link.

**Steps**
1. Add `password_resets` table (token hash, user id, expiry, used_at) with migration.
2. `POST /auth/reset-requests`: rate-limited; always returns 202.
3. `POST /auth/resets`: verifies token, sets the new password, marks the token used.
4. Email template and sending through the mailer adapter.
5. Reset page with both forms and error states.

**Files**
- `api/src/app/features/auth/reset.py` (new)
- `api/migrations/0004_password_resets.sql` (new)
- `web/src/features/auth/ResetPassword.tsx` (new)

**Tests**
- [ ] FR-003/AC1: Given a registered email, when a reset is requested, then one email with a link valid for 30 min is sent.
- [ ] FR-003/AC2: Given an expired or used link, when it is opened, then an error shows with a "send new link" action.
- [ ] FR-003/AC3: Given an unregistered email, when a reset is requested, then the response equals the registered case.
- [ ] NFR-004: Given 6 requests in 1 minute for one email, when the 6th arrives, then it returns 429.

**Verify**
```bash
uv run ruff check && uv run pytest api/tests/test_reset.py && pnpm --dir web test
```

**Done when**
- All tests above pass and verify is green.
- Status set to `done` and `check_plan.py --write` run.
````

Rules for the parser: the heading is `### U## · Title` (the checker also accepts `:`, `—` or `-` as the separator, and the same for `### FR-### · Title` in the PRD; use `·` for consistency); the field lines are bullets with bold labels exactly as above; the sections are bold labels on their own line (`**Steps**`, `**Files**`, `**Tests**`, `**Verify**`, `**Done when**`). Keep Files to paths you are reasonably sure of; mark guesses `(likely)`.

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

Run `scripts/check_plan.py` until it reports 0 errors (stop after three runs stuck on the same error, per SKILL.md rule 6), then `--write` to refresh `docs/plan/README.md` (status table, progress, dependency graph, ready units). Warnings are judgment calls: fix them or state in the unit why they don't apply.
