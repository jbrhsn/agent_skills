---
name: spec-plan
description: Turns a vague product idea, or a change to an existing codebase, into spec-driven docs for coding agents - a PRD (what and why, Given/When/Then acceptance criteria), a technical SPEC (how), and a phased development plan of dependency-mapped units with test cases - all under docs/. Use when the user wants to plan a new software project or feature, write a PRD or spec, break work into phases or tasks, or asks what to build first. Also use to execute the next unit of an existing docs/plan or to change requirements mid-build. Not for learning roadmaps or study plans (use create-learning-repo), or for writing code with no plan requested (use lean-code).
license: MIT
compatibility: Scripts need uv (they are stdlib-only Python 3.11+). Works with any agent that can read and write files.
metadata:
  version: "1.2.0"
  updated: "2026-11-02"
---

# Spec Plan

Idea → `docs/PRD.md` (what and why) → `docs/SPEC.md` (how) → `docs/plan/` (phases of units). The docs are committed to Git and are the source of truth for both humans and agents.

## Outcome

- The PRD, SPEC, and plan exist under `docs/`, at a depth that fits the project's size.
- `check_plan.py` reports 0 errors.
- The user has approved them.
- Any agent can take a ready unit (`check_plan.py --next`) and finish it using only that unit, the requirements it covers, and the SPEC sections it touches.

## What a good plan looks like

- **Requirements describe behaviour a test can check:** numbers, failure paths, and edge cases, not implementation.
- **Units are thin vertical slices.** Each delivers something a user can see (UI → API → data), not "all models, then all endpoints". Slices can be demoed, merged, and worked on in parallel.
- **Dependencies are real prerequisites,** and the graph is wide and shallow, so independent work runs in parallel.
- **Unknowns are visible.** An open question gets a `Q-###` entry with an owner. Units waiting on it are marked `blocked`, and the independent work is planned around it. A guessed contract ships wrong assumptions as facts.
- **Depth matches size.** A small feature gets a 1-2 page PRD and one phase file, not fifteen sections marked N/A.

Mediocre moves to avoid: asking what the code already answers, or what has an obvious default; vague acceptance criteria ("fast", "user-friendly"); tech choices in the PRD; inventing endpoints for an API whose contract isn't published; plans of more than about 40 units, which go stale before they finish.

## Firm rules

1. **What before how.** The PRD has no tech choices unless the user mandated them, and the SPEC adds no new requirements.
2. **Stable IDs and traceability.** `FR-###` / `NFR-###` → units `U##` → tests citing `FR-###/AC#`. Never renumber or reuse an ID: a removed requirement becomes `Won't`, and a removed unit becomes `dropped`.
3. **Never silently decide a blocking unknown,** meaning one that changes scope, architecture, data model, cost, or security. Ask about it or record it as a `Q-###`. A non-blocking unknown can become a recorded assumption the user can correct.
4. **Never delete a requirement, acceptance criterion, or test** just to make the checker pass.
5. **Use the PRD and unit heading formats exactly** as `references/prd.md` and `references/plan.md` show them, because `check_plan.py` parses them.

Everything else is a default. Ask questions in rounds of up to five, each with a recommended option (`references/clarify.md`). Show a short summary for approval after the PRD, the SPEC, and the plan; for a small change, the PRD and SPEC can be reviewed together. If the checker keeps failing on something only the user can settle (a missing requirement, acceptance criterion, or dependency), stop and ask rather than looping.

## Workflow

Read only the reference for the step you are on.

| Step | Do | Read |
|---|---|---|
| 0. Mode | New idea or existing repo? For an existing repo, map the codebase first | `references/existing-code.md` (existing repo only) |
| 1. Intake | Restate the idea in 3-5 lines; estimate the size tier | `references/plan.md` §1 |
| 2. Clarify | Question rounds until nothing blocking remains | `references/clarify.md` |
| 3. Scaffold docs | `uv run scripts/init_docs.py --name "<Project>"` | — |
| 4. PRD | Fill `docs/PRD.md`; get approval | `references/prd.md` |
| 5. SPEC | Fill `docs/SPEC.md`; get approval | `references/spec.md` |
| 6. Plan | Create the phase files (`init_docs.py --phase "<Name>"`, once per phase, in order), write the units, run `check_plan.py --write`; get approval | `references/plan.md`; `references/examples.md` for worked cases |
| 7. Hand-off | Offer to add the agent pointer to `AGENTS.md`/`CLAUDE.md` (`init_docs.py --agents-md`) | — |

Executing units or changing requirements later: `references/execute-and-change.md`.

## Scripts

Paths are relative to this skill's folder. Run the scripts from the target repo root with `uv run`.

- `scripts/init_docs.py --name "<Project>" [--phase "<Name>" ...] [--agents-md [FILE]] [--docs <path>]` creates `docs/PRD.md`, `docs/SPEC.md`, `docs/plan/README.md`, and the phase files from `assets/`. It never overwrites a file: it prints `+` for each file it created and `=` for each one left unchanged.
- `scripts/check_plan.py [--next] [--write] [--strict] [--docs <path>]` validates IDs, the dependency graph (no cycles, no dependencies on later phases), requirement and acceptance-criteria coverage, statuses, and leftover `{{placeholders}}`. It prints a summary, then `Errors (n):` and `Warnings (n):` lines in the form `path:line  message`, then `Ready now:`. It exits `1` on any error and `0` otherwise; warnings fail only with `--strict`. `--next` lists the units ready to start, and `--write` regenerates the status table and dependency graph in `docs/plan/README.md`.
