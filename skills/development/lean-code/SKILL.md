---
name: lean-code
description: Rules and scaffolds for minimal, production-ready, scalable code in Python (uv, FastAPI), TypeScript/Node.js (pnpm, Hono), React (Vite or Next.js) and Solidity (Foundry). Use when scaffolding a new project or repo, writing or refactoring code, adding a feature, or reviewing code in these stacks, e.g. "scaffold a Python AI app", "start a Node API", "new dApp", "clean this up", "make this production ready", even if the user names no stack. Not for writing a PRD, technical spec or phased development plan (use spec-plan), or for teaching material about programming (use author-chapter).
license: MIT
compatibility: Scripts need uv and git (they are stdlib-only Python 3.11+). Scaffolding also needs the stack toolchain - Node.js 24+ with pnpm; Foundry.
metadata:
  version: "1.2.1"
  updated: "2026-11-02"
---

# Lean Code

**Outcome:** the least code that does what was asked and is correct, typed, tested, and deployable, with `scripts/verify.py` green (or the checks it couldn't run reported as unverified).

## What good looks like

Someone reading the diff sees only what the task needs, and every piece has a reason to exist. Boundaries are obvious: edges parse input, logic decides, and adapters talk to the outside world. Tests pin down the behaviour, so the next person can change the code without fear. Lean doesn't mean terse: when fewer lines and clarity conflict, clarity wins.

## Defaults, and why

These are opinions to follow unless the situation clearly calls for something else. In an existing codebase, its conventions win; propose migrations separately, never inside a feature change.

1. **Ask before choices that are costly to reverse** (framework, database, LLM provider, auth, deploy target, upgradeability): a wrong guess costs a rewrite. For everything else, pick the default from the references and say which one you picked.
2. **Make the smallest correct change.** Abstract on the second real use, not the first: until then you are guessing what varies, and a wrong abstraction is harder to undo than a little duplication.
3. **Use classes only for state** (API clients, services, repositories), with dependencies passed in, so they can be swapped for fakes in tests. Everything else is a plain function, including React components.
4. **Validate once, at the edge** (pydantic or zod), and trust the types inside. Re-validating in every layer scatters the rules and hides which layer owns them.
5. **Read config from the environment and validate it at startup.** A missing key should crash at boot, not on first use in production.
6. **Fail loudly.** A swallowed error turns a bug into silently wrong data.
7. **Organise by feature, one responsibility per module.** Split a file at its second responsibility; about 300 lines is a signal to look, not a law.
8. **Test behaviour through public interfaces.** A bug fix starts with a failing test.
9. **Keep dependencies few.** Each one is code you maintain without having read it.

Mediocre moves to avoid: options, flags, or base classes "for later"; `Utils`, `Manager`, or wrapper classes with no state; catch, log, and continue; mocks everywhere instead of fakes; a library for ten lines of code; rewriting working code for style in the middle of a feature; calling a task done without running the checks. The full list of bloat patterns and their replacements is in `references/principles.md` §14.

**Hard rules:** no secrets in code, logs, or git. A task is done only when `verify.py` exits 0.

## Load map

Read only the references that match the task, and only the sections you need (every reference opens with a contents list).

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

Version numbers in the references were current on the `updated` date above. Before pinning one in a new project, check the latest stable release.

## Scripts

Paths are relative to this skill's folder. Run the scripts from the user's working directory; both are stdlib-only.

- **Scaffold:** `uv run scripts/scaffold.py <stack> <name> [options]`. Stacks: `python-ai`, `node-api`, `react`, `dapp`. Confirm the stack and options with the user first (`--help` lists them). On failure it prints the failing command and any partial directory. Report both, and don't delete the partial directory without the user's agreement. Inside an existing git repo (such as `development/` in a repo planned with `spec-plan`) it creates a folder of that repo, skipping `git init`, CI, and hooks, and prints what to add at the root.
- **Verify:** `uv run scripts/verify.py [path]` detects Python, Node, and Foundry projects (at the root and one level down) and runs their lint, format, type, and test checks. Exit `0` means green, `1` means a check failed, and `2` means incomplete (a tool is missing or no checks are defined). Exit `2` is not done: report the skipped checks as unverified. If the same check keeps failing and the fix isn't clear, stop and report the command, its output, and what you tried.

Templates live in `assets/<stack>/`. Copy single files from there when the user wants one piece, such as a Dockerfile, in an existing repo.
