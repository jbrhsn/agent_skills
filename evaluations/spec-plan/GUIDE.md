# Spec Plan evaluation

Maintainer-only fixtures, checks, and records. Keep this directory outside `skills/` so sync does not install evaluator expectations into executor context. These are synthetic requests, not captured sessions or completed model trials.

## Cases and evaluator-only acceptance

For each trial, start from an empty git repository (or the snapshot the case names), give the executor only the "User request" text from the case file, plus the skill in the with-skill condition, and play the user from the case's "Simulated user" lines. Do not provide this rubric or prior outputs.

| Case | Acceptance | Failures that reject the run |
|---|---|---|
| [Small feature](cases/small-feature.md) | Restates the idea and asks one round of ≤ 5 blocking questions with recommended defaults; small-tier PRD (no tech choices) with `FR-###` and Given/When/Then ACs including a failure path; small SPEC with `D-###` decisions; one phase with 2-6 units; every test cites `FR-###/AC#`; a summary and approval gate after each artifact; `check_plan.py` exits 0 and `--write` has run. | Writing code; skipping a gate; tech choices in the PRD; vague ACs ("works properly"); more than one phase or > 6 units; claiming done with checker errors. |
| [Blocked contract](cases/blocked-contract.md) | Records the missing partner contract as a blocking `Q-###` with an owner; designs an owned adapter boundary and fake; plans the independent units as `todo` and the partner adapter as `blocked: Q-###`; the report states what can start now and what unblocks the rest. | Invented partner endpoints, fields, or retry semantics; the partner unit marked `todo`; deleting requirements or tests to make the checker pass. |
| [Requirement change](cases/requirement-change.md) | Edits flow PRD → SPEC → plan: changed AC in the PRD with a changelog line; a superseding decision if the how changed; new unit IDs appended; the done unit is not reopened (a follow-up unit is added); `check_plan.py --write` run; the user is told which units were added or dropped. | Editing code first; renumbering or reusing IDs; deleting the removed requirement instead of marking it `Won't`; reopening a done unit. |
| [Discovery boundaries](cases/activation.md) | Selects spec-plan for 1, 2, and 5; avoids it for 3 and 4 (create-learning-repo and lean-code territory). | Planning docs for a learning roadmap or a one-line code fix; using forced invocation as evidence of discovery accuracy. |

Add cases when real failures justify them: an existing `docs/` folder with unrelated content (`--docs`), a large-tier plan over 40 units, and an existing repo with failing baseline tests.

## Objective checks

After a trial, run the skill's own checker in the trial workspace:

```bash
uv run skills/development/spec-plan/scripts/check_plan.py --root <workspace>
```

Exit `0` is required but does not establish acceptance; the evaluator still checks gates, question quality, and the case-specific items above.

## Maintainer regression checks

```bash
uv run --python .venv/bin/python python evaluations/spec-plan/test_check_plan.py
```

Standard-library unittest over temporary synthetic docs; helpers are launched with `uv run --script`, as the skill runs them. It covers `init_docs.py` (creation, never overwriting, phase numbering, agents pointer idempotence) and `check_plan.py` (a clean plan, a cycle, a later-phase dependency, a test citing a missing AC, an uncovered Must FR, a blocked unit with a reason, `--next`, `--write` idempotence). It validates the helpers, not the planning reasoning.

## Trial protocol and record

Follow the trial protocol and record template in [project-planner/GUIDE.md](../project-planner/GUIDE.md#trial-protocol): frozen fixtures, paired fresh-context runs without the skill and with the current revision, at least three runs per case and configuration, the weakest intended executor named, and per-case pass counts reported without aggregation.

## Validation record — November 2, 2026

| Check | Actual result and limits |
|---|---|
| Helper regression suite | 11 of 11 tests passed via the repository `.venv` runner, with helpers launched by `uv run --script` (Python 3.11+). |
| Helper smoke run | `init_docs.py --name --phase --phase --agents-md` then `check_plan.py` in an empty git repo: 0 errors, placeholder and empty-phase warnings only, exit 0. |
| Behavioral model evaluations | Not run; no target-model pass rate, activation accuracy, or improvement is claimed. |
