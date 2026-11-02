# Spec Plan

Turns a vague product idea, or a change to an existing codebase, into spec-driven docs that coding agents can execute: a PRD (what and why), a technical SPEC (how), and a phased plan of dependency-mapped units with test cases, all committed under `docs/`.

## Approach

`SKILL.md` runs an eight-step workflow: choose the mode (new idea or existing repo), restate the idea and size it, clarify in rounds of up to five questions, scaffold the docs, then write the PRD, SPEC and plan with a user approval gate after each. Requirements get stable IDs (`FR-###`, `NFR-###`) with Given/When/Then acceptance criteria; units (`U##`) cover requirements; tests cite `FR-###/AC#`. Anything unresolved becomes a `Q-###` rather than a guess, and units waiting on it are marked `blocked`.

After planning, the same skill executes units one at a time (`check_plan.py --next`), and routes requirement changes top-down through PRD, SPEC and plan before code.

## Bundled helpers

| Script | What it does |
|---|---|
| `scripts/init_docs.py` | Creates `docs/PRD.md`, `docs/SPEC.md`, `docs/plan/README.md` and numbered phase files from `assets/`; optionally appends a plan pointer to `AGENTS.md` or `CLAUDE.md`. Never overwrites. |
| `scripts/check_plan.py` | Validates IDs, dependencies (cycles, forward-phase references, dropped targets), requirement and AC coverage, statuses and leftover placeholders. Exit `1` on errors. `--next` lists ready units; `--write` regenerates the status table and mermaid dependency graph in the plan README. |

Both are stdlib-only and run with `uv run`. The checker establishes structural traceability, not that the requirements are right; the approval gates cover that.

## References

| Reference | Use |
|---|---|
| [Existing code](references/existing-code.md) | Mapping a repo before planning a change |
| [Clarify](references/clarify.md) | Question rounds, question bank, where answers are recorded, stop condition |
| [PRD](references/prd.md) | Section guide, requirement and AC format, NFRs, quality bar |
| [SPEC](references/spec.md) | Section guide, stack choice, diagrams, decisions table, rules for agents |
| [Plan](references/plan.md) | Size tiers, phases, units, dependencies, tests, the unit format the checker parses |
| [Examples](references/examples.md) | Worked cases: bounded feature, migration with an open decision, blocked on a missing contract |
| [Execute and change](references/execute-and-change.md) | Running units, handling surprises, changing requirements mid-build |

## Templates

`assets/PRD.md`, `assets/SPEC.md`, `assets/phase.md`, `assets/plan-README.md` and `assets/agents-pointer.md` are copied into the target repo by `init_docs.py`. The templates are a sensible default; the size tiers in `plan.md` decide which sections to fill.

Evaluation cases live in `evaluations/spec-plan/`.
