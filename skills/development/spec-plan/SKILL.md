---
name: spec-plan
description: Turns a vague product idea, or a change to an existing codebase, into spec-driven docs for coding agents - a PRD (what and why, Given/When/Then acceptance criteria), a UI/UX doc of screens, flows and visual style with styled single-file HTML mockups, a technical SPEC (how), and a phased development plan of dependency-mapped units with test cases, built UI-first on mock data when there is a frontend - all under docs/, with source code kept under development/. Use when the user wants to plan a new software project or feature, write a PRD, spec, UI/UX doc or wireframes, break work into phases or tasks, or asks what to build first. Also use to execute the next unit of an existing docs/plan or to change requirements mid-build. Not for learning roadmaps or study plans, or for writing code with no plan requested.
license: MIT
compatibility: Scripts need uv (they are stdlib-only Python 3.11+). Works with any agent that can read and write files.
metadata:
  version: "1.3.0"
  updated: "2026-12-18"
---

# Spec Plan

Idea → `docs/PRD.md` (what and why) → `docs/uiux.md` and `docs/wireframes.html` (what the user sees, when there is a UI) → `docs/SPEC.md` (how) → `docs/plan/` (phases of units). The docs are committed to Git and are the source of truth for both humans and agents. Source code lives under `development/`.

## Outcome

- The PRD, SPEC, and plan exist under `docs/` at a depth that fits the project's size, plus `uiux.md` and `wireframes.html` when the product has a user interface.
- A new repo has the layout: `docs/` for planning, `development/` for all code (a README placeholder until the first app arrives), `learnings/` and `content-creation/` when the project has them, and a root `README.md` and `AGENTS.md` that say what goes where. An existing repo was offered the layout and the user decided.
- `check_plan.py` reports 0 errors.
- The user has approved the docs, having opened the mockups.
- Any agent can take a ready unit (`check_plan.py --next`) and finish it using only that unit, the requirements and screens it covers, and the SPEC sections it touches.

## What a good plan looks like

- **Requirements describe behaviour a test can check:** numbers, failure paths, and edge cases, not implementation.
- **UI first when there is a UI.** The first phases build the frontend on mock data and mock functions, behind the same interface the backend implements later. The builder can then show the product to a client or in a portfolio from phase 1 or 2, client feedback arrives before a backend is built around the wrong screens, and visible progress keeps a builder going. A backend risk that could sink the idea still gets an early spike. Details: `references/plan.md` §2.
- **Mockups the client recognises as their product:** styled from the user's own brand and taste, filled with realistic content, every state designed, the main flow clickable, one file that opens anywhere.
- **Units are thin vertical slices.** Each delivers something a user can see, not "all models, then all endpoints". Under UI-first a slice is screen → service → mock first, and a later unit makes that feature real.
- **Dependencies are real prerequisites,** and the graph is wide and shallow, so independent work runs in parallel.
- **Unknowns are visible.** An open question gets a `Q-###` entry with an owner. Units waiting on it are marked `blocked`, and the independent work is planned around it. A guessed contract ships wrong assumptions as facts.
- **Depth matches size.** A small feature gets a 1-2 page PRD and one phase file, not fifteen sections marked N/A; a new button on an existing screen needs no UI docs.

Mediocre moves to avoid: asking what the code already answers, or what has an obvious default; vague acceptance criteria ("fast", "user-friendly"); tech choices in the PRD; a generic template look presented as the user's style; mocks that skip the shared interface, which then drift from the real API; phases of "all screens, then all endpoints"; inventing endpoints for an API whose contract isn't published; plans of more than about 40 units, which go stale before they finish.

## Firm rules

1. **What before how.** The PRD has no tech choices unless the user mandated them, `uiux.md` picks no frameworks, and the SPEC adds no new requirements.
2. **Stable IDs and traceability.** `FR-###` / `NFR-###` → screens `SCR-##` → units `U##` → tests citing `FR-###/AC#`. Never renumber or reuse an ID: a removed requirement becomes `Won't`, a removed screen stays with a "Removed" note, and a removed unit becomes `dropped`.
3. **Never silently decide a blocking unknown,** meaning one that changes scope, architecture, data model, cost, or security. Ask about it or record it as a `Q-###`. A non-blocking unknown can become a recorded assumption the user can correct.
4. **Never delete a requirement, acceptance criterion, or test** just to make the checker pass.
5. **Use the PRD, screen, and unit heading formats exactly** as `references/prd.md`, `references/uiux-guide.md`, and `references/plan.md` show them, because `check_plan.py` parses them.
6. **Never move existing code** (into `development/` or anywhere else) without the user's explicit yes. Moving breaks imports, CI, and deploy paths; when the user agrees, the move is its own unit.

Everything else is a default. Ask questions in rounds of up to five, each with a recommended option (`references/clarify.md`). Show a short summary for approval after the PRD, after `uiux.md` with the mockups (ask the user to open `wireframes.html`), after the SPEC, and after the plan; for a small change, the PRD and SPEC can be reviewed together. If the checker keeps failing on something only the user can settle (a missing requirement, acceptance criterion, or dependency), stop and ask rather than looping.

## Workflow

Read only the reference for the step you are on.

| Step | Do | Read |
|---|---|---|
| 0. Mode | New idea or existing repo? For an existing repo, map the codebase first and offer the layout | `references/existing-code.md` (existing repo only) |
| 1. Intake | Restate the idea in 3-5 lines; estimate the size tier; note whether it has a UI | `references/plan.md` §1 |
| 2. Clarify | Question rounds until nothing blocking remains, including look and feel for a UI | `references/clarify.md` |
| 3. Scaffold | `uv run scripts/init_docs.py --name "<Project>" --ui --layout --agents-md` (details below) | — |
| 4. PRD | Fill `docs/PRD.md`; get approval | `references/prd.md` |
| 5. UI/UX | Fill `docs/uiux.md`, build `docs/wireframes.html`; get approval for both together | `references/uiux-guide.md` |
| 6. SPEC | Fill `docs/SPEC.md`; get approval | `references/spec.md` |
| 7. Plan | Create the phase files (`init_docs.py --phase "<Name>"`, once per phase, in order), write the units, run `check_plan.py --write`; get approval | `references/plan.md`; `references/examples.md` for worked cases |
| 8. Hand-off | Tell the user how to open the mockups and which unit makes the first live demo possible | — |

Scaffold flags: drop `--ui` when there is no user interface. Use `--layout` for a new repo, or for an existing one only after the user accepted the move and the move unit is done. Add `--content-creation` when the user will write about the project, and `--claude-md` when they work in Claude Code. If the user wants a learning track, it goes in `learnings/`: check whether an available skill builds learning roadmaps or repositories and have it write there. If there is none, offer a short `learnings/README.md` with topics in order. Then rerun `init_docs.py --layout` afterwards so the README lists it.

Executing units or changing requirements later: `references/execute-and-change.md`.

## Scripts

Paths are relative to this skill's folder. Run the scripts from the target repo root with `uv run`.

- `scripts/init_docs.py [--name "<Project>"] [--ui] [--phase "<Name>" ...] [--layout] [--agents-md [FILE]] [--content-creation] [--claude-md] [--docs <path>]` creates the docs from `assets/`: `--name` the PRD, SPEC, and plan README; `--ui` `uiux.md` and `wireframes.html`; `--phase` numbered phase files. `--layout` creates `development/README.md`, adds the layout section to `README.md` (creating it if missing), and adds the layout rules to the agents file; `--agents-md` adds the plan pointer; `--content-creation` creates `content-creation/README.md`; `--claude-md` creates a `CLAUDE.md` that imports `AGENTS.md`. It never overwrites your files. It prints `+` for created, `~` for a block added to or refreshed in an existing file (the README layout section is regenerated between its markers on each `--layout` run), and `=` for unchanged.
- `scripts/check_plan.py [--next] [--write] [--strict] [--docs <path>]` validates IDs, the dependency graph (no cycles, no dependencies on later phases), requirement and acceptance-criteria coverage, the screens units cover, statuses, and leftover `{{placeholders}}`. It also warns about screens no unit covers, screens missing from `wireframes.html`, and mockups that load files from the network. It prints a summary, then `Errors (n):` and `Warnings (n):` lines in the form `path:line  message`, then `Ready now:`. It exits `1` on any error and `0` otherwise; warnings fail only with `--strict`. `--next` lists the units ready to start, and `--write` regenerates the status table and dependency graph in `docs/plan/README.md`.
