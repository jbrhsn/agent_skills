---
name: lean-code
description: Keeps code minimal, readable and production-ready - writes features and fixes as the smallest correct diff, simplifies and de-bloats existing code, reviews it, and scaffolds new projects in Python (uv, FastAPI), TypeScript/Node.js (pnpm, Hono), React (Vite or Next.js), Solidity (Foundry) and Rust (Cargo, axum, clap). Use when writing, fixing or refactoring code, adding a feature, reviewing code, or scaffolding a project or repo, e.g. "scaffold a Python AI app", "start a Node API", "new Rust service", "clean this up", "simplify this", "this is too complex", "reduce the code", "remove dead code", "make this production ready", even if the user names no stack. Not for writing a PRD, technical spec or phased development plan, or for teaching material about programming.
license: MIT
compatibility: Scripts need uv and git (they are stdlib-only Python 3.11+). Scaffolding also needs the stack toolchain - Node.js 24+ with pnpm; Foundry; Rust via rustup (1.100+ for the dependency cooldown).
metadata:
  version: "1.4.0"
  updated: "2026-12-18"
---

# Lean Code

**Outcome:** the least code that does what was asked and is correct, typed, tested, and deployable. `scripts/verify.py` passes, or fails only where it already failed before your change, and anything it couldn't run is reported as unverified.

## What good looks like

Someone reading the diff sees only what the task needs: a reviewer could not delete a line without losing behaviour or clarity. Boundaries are obvious: edges parse input, logic decides, and adapters talk to the outside world. Tests pin down the behaviour, so the next person can change the code without fear. Lean doesn't mean terse: when fewer lines and clarity conflict, clarity wins.

## Workflow

The order matters: most bloat is prevented in step 2 (reuse instead of rewrite) and removed in step 5 (subtraction). For "clean this up", "simplify" or a review, follow the simplify mode in `references/review.md` instead.

1. **Pin down the task.** State in one line what must change and the behaviour that proves it works. Everything else is out of scope: note it for the report, don't build it.
2. **Read before writing.** Open the files you'll touch and their tests. Search the repo for code that already does part of the job (`rg -n "slug|slugify"`), then the standard library and existing dependencies. Reuse what exists and follow the conventions you find. In an existing repo, run `scripts/verify.py` once now, so you know which checks already fail.
3. **Plan the smallest diff.** List the files you'll change. Prefer extending an existing function or module over adding a new one, and size the structure to the task (table below). A new dependency, layer or abstraction needs a one-line reason.
4. **Write it.** For a bug, write the failing test first. Add one test per behaviour you add or change.
5. **Subtraction pass.** Read your diff as a strict reviewer. Each "no" below is something to delete or revert:
   - Is every added file, function, class and parameter needed by this task now? (One caller and no clarity gain: inline it. A parameter nobody passes a non-default value for: make it a constant.)
   - Does every `try`/`catch`, null check, fallback and default handle a case that can really happen, better than failing loudly would?
   - Did the task ask for every behaviour you added (validation, options, endpoints, logging, caching, retries)?
   - Does every comment explain *why*? Is all debug output, commented-out code and the old version of replaced code gone?
   - Is every changed line part of the task (no reformatting, renames, import reshuffles or type hints in untouched code)?
   - Does each test check behaviour a caller would notice, without repeating another test?
6. **Verify and report.** Run `scripts/verify.py`. Report the files changed (`git diff --stat`), the verify result (and any failures that predate you), and **Not added**: improvements you noticed but left out, as suggestions. Ideas go in the report, not in the code.

`references/examples.md` shows these steps on a feature, a bug fix and a cleanup.

## Size the structure to the task

| The code is | Structure |
|---|---|
| A script or tool under ~200 lines | One file of functions. No classes, layers or config objects |
| A small app or service | One module per feature; a class only for a client or other state |
| Several features | Feature folders (routes, service, schemas) and one adapter per external system |
| Several deployables or teams | Packages or a workspace |

Move up a row only when the current one hurts (a file with two responsibilities, a second feature needing the same code), never in anticipation.

## Defaults, and why

These are opinions to follow unless the situation clearly calls for something else. In an existing codebase, its conventions win; propose migrations separately, never inside a feature change.

1. **Ask before choices that are costly to reverse** (framework, database, LLM provider, auth, deploy target, upgradeability): a wrong guess costs a rewrite. For everything else, pick the default from the references and say which one you picked.
2. **Make the smallest correct change.** Tolerate one duplicate; extract on the third copy, or on the second when the copies must change together. Until then you are guessing what varies, and a wrong abstraction is harder to undo than a little duplication.
3. **Use classes only for state** (API clients, services, repositories; in Rust, a struct with an `impl`), with dependencies passed in, so they can be swapped for fakes in tests. Everything else is a plain function, including React components.
4. **Validate once, at the edge** (pydantic, zod, or serde into validated Rust types), and trust the types inside. Re-validating in every layer scatters the rules and hides which layer owns them.
5. **Read config from the environment and validate it at startup.** A missing key should crash at boot, not on first use in production.
6. **Fail loudly.** A swallowed error turns a bug into silently wrong data.
7. **One responsibility per module.** Split a file at its second responsibility; about 300 lines is a signal to look, not a law.
8. **Test behaviour through public interfaces.** A bug fix starts with a failing test.
9. **Keep dependencies few.** Each one is code you maintain without having read it.

## Bloat that models typically add

| Bloat | Instead |
|---|---|
| Checks the types already rule out (`if x is None` on a non-optional value, `isinstance` on a typed parameter) | Trust the type |
| `try`/`catch` that logs and continues, or returns `None` or a default | Let it raise; handle it at the edge |
| Silent fallbacks (`.get(key, {})`, `?? []`, a default for a required setting) | Fail on missing data |
| Comments that narrate the code; docstrings on private helpers | Delete them; comment only the why |
| Wrappers, managers, factories, and interfaces with one implementation | Call the thing directly |
| Options, flags and parameters "for flexibility" | A constant until a caller needs a second value |
| Unrequested endpoints, validation, flags, caching, retries | A "Not added" line in the report |
| Route → controller → service → repository → DTO → mapper for one small feature | The fewest layers that keep edges and logic apart |
| The old code path kept next to the new one; compatibility shims nobody needs | Replace it; git remembers |
| A test per getter, assertions on mock calls, copy-pasted test cases | One test per behaviour; a parametrized table |

The full catalog, with before/after code, is in `references/principles.md` §14.

**Hard rules:** no secrets in code, logs, or git. Never call a task done without running `verify.py`: done means exit 0, or failures that already existed before your change, named in the report.

## Load map

Read only the references that match the task, and only the sections you need (every reference opens with a contents list).

| Task | Read |
|---|---|
| Any code change (once per session) | `references/principles.md` and `references/examples.md` |
| Python | `references/python.md` |
| TypeScript or Node.js | `references/typescript.md` |
| Node.js HTTP API | `references/typescript.md` + `references/node-api.md` |
| React (Vite or Next.js) | `references/typescript.md` + `references/react.md` |
| Solidity / dApp | `references/solidity.md` (+ `references/react.md` for the web app) |
| Rust (services, CLIs, libraries) | `references/rust.md` |
| New project or repo | `references/scaffolding.md`, then run the scaffold script |
| Docker, CI, git hooks, deploy, logging, secrets | `references/production.md` |
| Reviewing, simplifying or refactoring existing code | `references/review.md` |

Version numbers in the references were current on the `updated` date above. Before pinning one in a new project, check the latest stable release.

## Scripts

Paths are relative to this skill's folder. Run the scripts from the user's working directory; both are stdlib-only.

- **Scaffold:** `uv run scripts/scaffold.py <stack> <name> [options]`. Stacks: `python-ai`, `node-api`, `react`, `dapp`, `rust` (`--kind api|cli`). Confirm the stack and options with the user first (`--help` lists them), and say that it downloads packages. They go into the project's own folder and `.gitignore`, never into a global install; a missing toolchain is the user's to install. On failure it prints the failing command and any partial directory. Report both, and don't delete the partial directory without the user's agreement. Inside an existing git repo (such as `development/` in a repo that keeps docs and code apart) it creates a folder of that repo, skipping `git init`, CI, and hooks, and prints what to add at the root.
- **Verify:** `uv run scripts/verify.py [path]` detects Python, Node, Foundry, and Cargo projects (at the root and one level down) and runs the lint, format, type, and test checks each project has configured. Exit `0` means green, `1` means a check failed, and `2` means incomplete (a tool is missing, or tests exist that it can't run). Exit `2` is not done: report the skipped checks as unverified. A failure that was already there in step 2 is not yours to fix; report it. If a check you caused keeps failing and the fix isn't clear, stop and report the command, its output, and what you tried.

Templates live in `assets/<stack>/`. Copy single files from there when the user wants one piece, such as a Dockerfile, in an existing repo.
