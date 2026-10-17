# Project Planner

Create a practical plan for a new product, substantial feature, migration, or learning project. It covers web, data engineering, Web3, Android/iOS, and troubleshooting work.

The planner reads available project evidence, asks about material unknowns, and distinguishes confirmed constraints from reversible assumptions. It does not require an interview when the brief is sufficient, impose repeated document approvals, or stop an authorized build in a separate session.

The entrypoint gives an ordered workflow with completion conditions for evidence, unknowns, artifact selection, contracts, implementation units, and validation. [Planning examples](references/planning-examples.md) demonstrate a one-document feature, a blocked migration, and a nearby request that does not need planning.

Discovery and surface-specific questions share one [interview guide](references/interview.md). Requirements, interfaces, testing, domains, and learning remain separate references loaded for their respective tasks. Each supplies decision rules, completion criteria, or worked examples; templates capture the resulting evidence instead of requiring the executor to infer missing policy from headings. Domain tables apply only to triggered risks, not as a universal feature checklist.

## Deliverables

For a substantial project, defaults are `docs/prd.md`, `docs/uiux.md` (or an interaction contract), and `docs/plan/` with implementation units, dependencies, acceptance checks, and release verification. Small features can use one plan. Existing paths and document conventions take precedence.

Plans include domain-specific failure behavior: replay and backfill for data, finality and signing for Web3, lifecycle and offline recovery for mobile, and authorization and cache isolation for web. Proposed performance/reliability targets include measurement conditions and remain labeled assumptions until established.

When a plan is intended for coding agents, ready units carry the starting state, settled behavior, relevant contracts/examples, prerequisites, and a check with an expected result. Shared contracts have an owner and integration check. A [worked handoff](references/handoff-example.md) illustrates the desired detail without imposing its format on every project; contradicted assumptions are updated in the authoritative plan before affected work continues.

To support execution across model capabilities, the planner splits work by coherent, verifiable outcomes, settles consequential internal design, and identifies choices the executor may make locally. Focused reading lists make units usable without the planner's conversation history. Substantial agent-executed plans receive a representative handoff walkthrough; builds spanning agents or sessions use compact execution records in the plan or an existing tracker. These practices improve clarity without requiring extra documents or proving performance on a particular model.

Optional `learnings/` documents connect relevant concepts and exercises to the build. Templates are adaptable; test cases can be linked instead of copied into multiple documents.

Planning alone writes documents. If the request includes implementation, the agent continues after sufficient planning within the same authorization. Review gates apply when requested or a consequential decision is unresolved.

See [SKILL.md](SKILL.md) for resource routing. Quality checks establish document consistency and actionable coverage; they do not certify the software or execute the planned tests.

## Structural validation

The standard-library-only `scripts/validate_plan.py` checks supported local Markdown links and heading fragments. An optional explicit dependency index adds duplicate/unknown unit ID, missing document, and cycle checks without imposing a fixed Markdown layout. See [quality gates](references/quality-gates.md) for invocation, index format, exit codes, unsupported syntax, and recovery. It requires Python 3.9+; run through `uv run` with the target project's local `.venv`. It does not infer prose dependencies, validate requirement coverage, or establish readiness.

Maintainer cases, regression tests, and evaluation records live outside the installed skill in `evaluations/project-planner/` in the source repository. Target-model effectiveness requires repeated behavioral trials; structural validation and fictional walkthroughs do not demonstrate it.
