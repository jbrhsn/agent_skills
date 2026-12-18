# Spec Plan

Turns a vague product idea, or a change to an existing codebase, into docs that coding agents can execute: a PRD (what and why), a technical SPEC (how), and a phased plan of dependency-mapped units with test cases, all committed under `docs/`.

## How it works

The agent maps the codebase (for an existing repo), restates and sizes the idea, and asks clarifying questions in rounds of up to five, each with a recommended answer. It then writes the PRD, SPEC, and plan, getting your approval along the way. Requirements get stable IDs (`FR-###`, `NFR-###`) with Given/When/Then acceptance criteria; units (`U##`) cover requirements; tests cite `FR-###/AC#`. Anything unresolved becomes a `Q-###` with an owner rather than a guess, and units that wait on it are marked `blocked`.

After planning, the same skill executes units one at a time (`check_plan.py --next`) and routes requirement changes top-down through PRD → SPEC → plan before any code.

## Bundled helpers

| Script | What it does |
|---|---|
| `scripts/init_docs.py` | Creates the PRD, SPEC, plan README, and numbered phase files from `assets/`; optionally adds a plan pointer to `AGENTS.md` or `CLAUDE.md`. Never overwrites. |
| `scripts/check_plan.py` | Validates IDs, dependencies, requirement and acceptance-criteria coverage, statuses, and leftover placeholders. `--next` lists ready units; `--write` regenerates the status table and dependency graph. |

The checker proves the plan is traceable, not that the requirements are right; your approval covers that.

## References

| Reference | Use |
|---|---|
| [Existing code](references/existing-code.md) | Mapping a repo before planning a change |
| [Clarify](references/clarify.md) | Question rounds, question bank, where answers go, when to stop |
| [PRD](references/prd.md) | Sections, requirement and AC format, NFRs, quality bar |
| [SPEC](references/spec.md) | Sections, stack choice, diagrams, decisions, rules for agents |
| [Plan](references/plan.md) | Size tiers, phases, units, dependencies, tests, the unit format the checker parses |
| [Examples](references/examples.md) | A bounded feature, a migration with an open decision, a plan blocked on a missing contract |
| [Execute and change](references/execute-and-change.md) | Running units, handling surprises, changing requirements mid-build |

The templates in `assets/` are sensible defaults; the size tier decides which sections to fill.
