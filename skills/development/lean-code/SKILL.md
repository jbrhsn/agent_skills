---
name: lean-code
description: Rules and scaffolds for minimal, production-ready, scalable code in Python (uv, FastAPI), TypeScript/Node.js (pnpm, Hono), React (Vite or Next.js) and Solidity (Foundry). Use when scaffolding a new project or repo, writing or refactoring code, adding a feature, or reviewing code in these stacks, e.g. "scaffold a Python AI app", "start a Node API", "new dApp", "clean this up", "make this production ready", even if the user names no stack. Not for writing a PRD, technical spec or phased development plan (use spec-plan), or for teaching material about programming (use author-chapter).
license: MIT
compatibility: Scripts need uv and git (they are stdlib-only Python 3.11+). Scaffolding also needs the stack toolchain - Node.js 24+ with pnpm; Foundry.
metadata:
  version: "1.1.0"
  updated: "2026-11-02"
---

# Lean Code

Write the least code that is correct, typed, tested and deployable. Load detail on demand: read only the reference rows that match the task, and only the sections you need (every reference starts with a contents list).

## Non-negotiables

1. **Ask, don't assume.** If the user has not fixed a costly-to-change choice (framework, database, LLM provider, auth, deploy target, upgradeability), ask before writing code.
2. **Smallest correct change.** No speculative layers, options or config. Abstract on the second real use, not the first. Delete before adding.
3. **Classes for stateful units only** (API clients, services, repositories), with dependencies passed in. Stateless logic stays a plain function. React components are functions.
4. **Types at every boundary.** Validate external input once, at the edge (pydantic / zod). Trust it inside.
5. **Config from environment, validated at startup.** Fail fast. No secrets in code, logs or git.
6. **Fail loudly.** No bare `except`, no empty `catch`, no swallowed errors.
7. **One module, one responsibility.** Split a file at its second responsibility or ~300 lines.
8. **Test behaviour.** Every new endpoint, public function or contract method gets a test.
9. **Few dependencies.** Prefer the standard library and existing deps; justify each new one.
10. **Done means green.** Run `scripts/verify.py` before saying a task is finished; only exit code 0 counts as done (see Scripts).

In an existing codebase, its conventions win over these rules; propose migrations separately, never inside a feature change.

Version numbers in the references (Python, Node, Solidity, framework majors) were current on the `updated` date above. Before pinning a version in a new project, confirm the latest stable release; the rules do not depend on the exact numbers.

## Load map

| Task | Read |
|---|---|
| Any code change (once per session) | `references/principles.md` |
| Python | `references/python.md` |
| TypeScript or Node.js | `references/typescript.md` |
| Node.js HTTP API | `references/typescript.md` + `references/node-api.md` |
| React (Vite or Next.js) | `references/typescript.md` + `references/react.md` |
| Solidity / dApp | `references/solidity.md` (+ `references/react.md` for the web app) |
| New project or repo | `references/scaffolding.md`, then run the scaffold script |
| Docker, CI, git hooks, deploy, logging, secrets | `references/production.md` |
| Reviewing or refactoring existing code | `references/review.md` |

## Scripts

Run from the user's working directory; paths below are relative to this skill's folder. Both scripts are stdlib-only, so `uv run` needs no project environment.

- **Scaffold:** `uv run scripts/scaffold.py <stack> <name> [options]`. Stacks: `python-ai`, `node-api`, `react`, `dapp`. Run with `--help` and confirm the stack and options with the user first. On failure it prints the failing command and any partial directory; report both to the user and do not rerun until the cause is fixed and the partial directory is removed with their agreement.
- **Verify:** `uv run scripts/verify.py [path]` detects Python, Node and Foundry projects (root and one level down) and runs their lint, format, type and test checks. Exit `0` = green; `1` = a check failed; `2` = incomplete (a tool is missing or a project defines no checks), which is not done.

When verify fails, fix the reported check and rerun. After three failing runs on the same check, stop and report the failing command, its output summary and what you tried. When it returns `2`, report the skipped checks as unverified rather than calling the task finished.

Templates live in `assets/<stack>/`; copy single files from there when a user wants one piece (for example a Dockerfile) in an existing repo.
