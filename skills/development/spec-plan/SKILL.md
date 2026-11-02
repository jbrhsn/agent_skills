---
name: spec-plan
description: Turns a vague product idea, or a change to an existing codebase, into spec-driven docs for coding agents - a PRD (what and why, Given/When/Then acceptance criteria), a technical SPEC (how), and a phased development plan of dependency-mapped units with test cases - all under docs/. Use when the user wants to plan a new software project or feature, write a PRD or spec, break work into phases or tasks, or asks what to build first. Also use to execute the next unit of an existing docs/plan or to change requirements mid-build. Not for learning roadmaps or study plans (use create-learning-repo), or for writing code with no plan requested (use lean-code).
license: MIT
compatibility: Scripts need uv (they are stdlib-only Python 3.11+). Works with any agent that can read and write files.
metadata:
  version: "1.1.0"
  updated: "2026-11-02"
---

# Spec Plan

Idea → `docs/PRD.md` (what/why) → `docs/SPEC.md` (how) → `docs/plan/` (phases of units). Docs are committed to git: they are the source of truth for humans and agents. Read only the reference for the step you are on.

## Rules

1. **Never assume.** Unknowns that change scope, architecture, data model or cost are asked, in rounds of up to 5 questions (`references/clarify.md`). Anything left open is recorded as `Q-###`, never silently decided.
2. **What before how.** The PRD has no tech choices; the SPEC has no new requirements.
3. **Gate each artifact.** Show a short summary of the PRD, then the SPEC, then the plan, and get the user's approval before starting the next.
4. **Stable IDs, full traceability.** `FR-###` / `NFR-###` → units `U##` → tests citing `FR-###/AC#`. IDs are never renumbered or reused.
5. **Lean docs.** Scale depth to project size (`references/plan.md` §1). Write facts and decisions, not filler. If a section doesn't apply, write "N/A" and why, in one line.
6. **Green before done.** Run `scripts/check_plan.py` after every edit to the plan and fix all errors. After three runs that still report the same error, stop: show the user the error, the edits you tried, and the decision you need (usually a missing requirement, AC or dependency only they can settle). Never delete a requirement, AC or test to make the checker pass.
7. **Blocked is a valid result.** If a unit depends on a contract, schema or decision nobody can supply yet, mark it `blocked: <what is missing>` and plan the independent work around it rather than inventing the missing piece.

## Workflow

| Step | Do | Read |
|---|---|---|
| 0. Mode | New idea, or existing repo? For an existing repo, map the codebase first | `references/existing-code.md` (existing repo only) |
| 1. Intake | Restate the idea in 3-5 lines; estimate size tier | `references/plan.md` §1 |
| 2. Clarify | Question rounds until nothing blocking remains | `references/clarify.md` |
| 3. Scaffold docs | `uv run scripts/init_docs.py --name "<Project>"` | — |
| 4. PRD | Fill `docs/PRD.md`; gate | `references/prd.md` |
| 5. SPEC | Fill `docs/SPEC.md`; gate | `references/spec.md` |
| 6. Plan | Create phase files (`init_docs.py --phase "<Name>"`, once per phase, in order), write units, `check_plan.py --write`; gate | `references/plan.md`; `references/examples.md` for worked cases |
| 7. Hand-off | Offer to add the agent pointer to `AGENTS.md`/`CLAUDE.md` (`init_docs.py --agents-md`) | — |

Executing units or changing requirements later: `references/execute-and-change.md`.

## Scripts

Paths are relative to this skill's folder; run them from the target repo root with `uv run`.

- `scripts/init_docs.py --name "<Project>" [--phase "<Name>" ...] [--agents-md [FILE]] [--docs <path>]`: creates `docs/PRD.md`, `docs/SPEC.md`, `docs/plan/README.md` and phase files from `assets/`. Never overwrites; prints `+` for created and `=` for files left unchanged.
- `scripts/check_plan.py [--next] [--write] [--strict] [--docs <path>]`: validates IDs, the dependency graph (no cycles, no forward-phase deps), requirement and acceptance-criteria coverage, statuses and leftover `{{placeholders}}`. Prints a summary, then `Errors (n):` and `Warnings (n):` lines as `path:line  message`, then `Ready now:`. Exit `1` on any error, `0` otherwise (warnings never fail unless `--strict`). `--next` lists units ready to start; `--write` regenerates the status table and dependency graph in `docs/plan/README.md`.
