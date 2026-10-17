# Lean Coder

Guidance for building and maintaining software whose behavior can be explained, tested, and operated. Supports implementation, review, refactoring, performance work, troubleshooting, and debugging without line-count goals or a fixed architecture.

The agent inspects repository instructions and the working tree, selects the requested mode, defines observable acceptance criteria, makes a focused change when authorized, and verifies affected behavior. Helpers, dependencies, and tests are selected for their value rather than arbitrary size or mock-count limits. A diagnosis or review stays within that scope unless a fix is requested. Refactoring preserves behavior; optimization requires comparable measurements before claiming a benefit.

The entrypoint now makes intermediate completion conditions explicit: scope, inspected path, selected references/environment, acceptance/checks, authorized work, and verified or blocked reporting. [Verification selection](references/verification/GUIDE.md) maps changed properties to meaningful evidence. Language/domain guides retain separate loading boundaries and pair selected hazards with correction criteria and discriminating checks; these examples illustrate decisions, not mandatory architectures or claims of completed tests.

| Area | Practical focus |
|---|---|
| Web | Server authorization, cache isolation, API compatibility, accessible states, measured browser/backend performance |
| Data engineering | Grain/schema contracts, replay, partial writes, backfills, data quality, streaming recovery, Spark/SQL execution |
| Web3 | Chain/account identity, transaction lifecycle, signatures, indexing/reorgs, contract invariants/upgrades |
| Android / iOS | Lifecycle, cancellation, offline state, secure storage, permissions, persistence migrations, release-device validation |
| Troubleshooting | Reproduction, evidence, hypothesis testing, root cause, bounded mitigation, regression verification |

[SKILL.md](SKILL.md) routes to focused language and domain guides. Load only relevant references. Production guidance scales with operational risk; routine edits do not require a full audit.

For languages without a dedicated guide, inspect the local toolchain, resource and error semantics, concurrency model, and project checks, then apply relevant domain guidance. Changes to durable writes, retries, shared state, unbounded input, or schemas trigger the applicable production sections. New throughput-sensitive paths establish capacity assumptions and resource limits before adding infrastructure.

The reference guides include concrete decisions for commit/retry boundaries, cache ownership, late-data recovery, SQL null and window semantics, async task ownership, lifecycle races, and artifact/runtime compatibility. Verification targets those properties at their owning boundaries; local mocks or successful builds establish only the behavior they actually exercise. Python setup explicitly checks interpreter requirements before creating or repairing an environment.

The Python, Kotlin, React Native and Solidity guides also link official sources for boundary/ownership, observable state, platform recovery and contract encoding/accounting decisions. Their conditional rules pair implementation choices with discriminating checks and version/compatibility limits; they do not require dependencies, architecture migrations or newer runtimes merely to follow a best-practices list.

Lean design means minimum necessary code with clear contracts and failure behavior. Check existing code and standard/platform capabilities before adding dependencies; preserve useful abstractions and avoid speculative ones. [Decision examples](references/lean-decisions/GUIDE.md) clarify these tradeoffs without imposing LOC limits.

Maintainer evaluation materials live outside the installed skill at `evaluations/lean-coder/GUIDE.md` in the distribution repository. They cover representative tasks, activation boundaries, scoring, and comparisons with and without the skill. They are not needed during ordinary coding, and their presence does not establish measured effectiveness.

The evaluation package includes isolated synthetic task snapshots and evaluator-only acceptance checks for a formatter repair, authorization/replay, review-only scope, and an unavailable integration prerequisite. The package separates original behavior, reference repair checks, and model trials. Passing fixture checks shows that the cases discriminate those implementations; target-model trials are still required to measure skill effectiveness.

Results include changes or findings, verification commands with passed/failed/not-run status, and material limitations. Reproducible fixes should demonstrate failure before repair and success afterward when practical. Completion requires the requested behavior and relevant checks; blocked work reports the precise missing prerequisite. Reviews report substantiated findings with severity and locations. Python commands use `uv run` with the target project's `.venv`; installing uv requires confirmation if absent. Newly authored executable programs are saved under the target project's `.temp/` before execution.

The skill uses portable Markdown and relative reference links, without requiring a particular agent API or delegation facility. Implementation requires file editing and the relevant project toolchain; read-only runtimes can review and diagnose within their available evidence. Network documentation, integration environments, and device tooling are conditional prerequisites. No specific smaller model or measured quality ratio is assumed.
