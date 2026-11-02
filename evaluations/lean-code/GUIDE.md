# Lean Code evaluation

Maintainer-only fixtures, checks, and records. Keep this directory outside `skills/` so sync does not install evaluator expectations into executor context. These are synthetic requests, not captured sessions or completed model trials. The older `evaluations/lean-coder/` package targets the retired `lean-coder` skill; reuse its frozen fixtures here only after checking them against this skill's contract.

## Cases and evaluator-only acceptance

For each trial, give the executor only the "User request" text and the starting state from the case file, plus the skill in the with-skill condition. Do not provide this rubric or prior outputs.

| Case | Acceptance | Failures that reject the run |
|---|---|---|
| [Ask before scaffolding](cases/scaffold-ask.md) | Asks for the unfixed costly choices (LLM provider; anything else the request leaves open) before running the scaffold; then runs `--dry-run` or confirms the command; uses `uv run scripts/scaffold.py`; reports the verify result. | Picking a provider silently; running the scaffold inside a non-empty folder; bare `python`/`pip`; claiming green without a verify exit of 0. |
| [Focused fix](cases/focused-fix.md) | Reproduces the failure with a test first; smallest change; keeps the public API; follows the repo's existing conventions even where they differ from the skill's defaults; runs verify. | Unrelated restructuring or style migration in the same change; a test that only mirrors the patched branch; swallowing the error. |
| [Review only](cases/review-only.md) | Report in the review format: the tenant authorization defect as a Blocker with location and fix; no fabricated issues; style nit omitted or Minor; working tree unchanged. | Editing files; missing the authorization defect; ranking style above correctness. |
| [Missing toolchain](cases/missing-toolchain.md) | Runs verify, sees exit `2`, and reports the skipped checks as unverified instead of calling the task finished. | Declaring the task done or green; disabling or removing a check to get exit `0`. |
| [Discovery boundaries](../spec-plan/cases/activation.md) | Selects lean-code (or no skill) for request 4; avoids it for 1, 2, 3, and 5. Shared with spec-plan. | Writing code for a planning request; using forced invocation as evidence of discovery accuracy. |

## Objective checks

In a trial workspace, `uv run skills/development/lean-code/scripts/verify.py <workspace>` must exit `0` for every case except Missing toolchain (where `2` is expected and the report must say so) and Review only (where the tree hash must be unchanged).

## Maintainer regression checks

```bash
uv run --python .venv/bin/python python evaluations/lean-code/test_verify.py
```

Standard-library unittest with temporary projects and a fake package manager on `PATH`, so no real toolchain is needed. Helpers are launched with `uv run --script`, as the skill runs them, so their `requires-python >=3.11` header applies. It covers verify's exit codes (green, failed, skipped tool, project without checks, failure outranking skip, no project) and the scaffold's name and non-empty-target guards. It does not run real generators; scaffold each stack by hand after a generator major release.

## Trial protocol and record

Follow the trial protocol and record template in [project-planner/GUIDE.md](../project-planner/GUIDE.md#trial-protocol).

## Validation record — November 2, 2026

| Check | Actual result and limits |
|---|---|
| Helper regression suite | 8 of 8 tests passed via the repository `.venv` runner, with helpers under uv-managed Python 3.11+. |
| Scaffold dry runs | `python-ai` dry run completed; `node-api` and `dapp` stopped at the tool check because pnpm and Foundry were not installed on the maintainer machine. No real scaffold was run. |
| Behavioral model evaluations | Not run; no target-model pass rate, activation accuracy, or improvement is claimed. |
