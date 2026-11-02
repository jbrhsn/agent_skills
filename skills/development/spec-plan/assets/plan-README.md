# Development plan: {{PROJECT}}

Built from [PRD](../PRD.md) and [SPEC](../SPEC.md). One file per phase; each phase holds units of work with dependencies, steps, tests and a verify command.

**How to work this plan:** take a unit from "Ready now", set it `in-progress`, implement it, run its Verify, tick its tests, set it `done`, run `check_plan.py --write`, commit as `U##: <title>`. Never start a unit whose dependencies aren't `done`. Requirement changes go PRD → SPEC → plan before code.

<!-- plan-status:start -->
_Run `check_plan.py --write` to generate the status table and dependency graph._
<!-- plan-status:end -->
