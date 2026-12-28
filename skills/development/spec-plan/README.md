# Spec Plan

<p align="center">
  <img src="../../../assets/readme/hero-spec-plan.svg" alt="From vague idea to buildable plan: requirements, mockups and ordered units" width="100%">
</p>

Turns a vague product idea, or a change to an existing codebase, into docs that coding agents can execute: a PRD (what and why), a UI/UX doc with styled HTML mockups (when there is a UI), a technical SPEC (how), and a phased plan of dependency-mapped units with test cases, all committed under `docs/`, with the code under `development/`.

## How it works

<p align="center">
  <img src="../../../assets/readme/diagram-spec-plan.svg" alt="PRD, UI/UX, SPEC, plan, then build one ready unit at a time" width="100%">
</p>

The agent maps the codebase (for an existing repo), restates and sizes the idea, and asks clarifying questions in rounds of up to five, each with a recommended answer, including the look and feel you want. It then writes the PRD, the UI/UX doc and mockups, the SPEC, and the plan, getting your approval along the way. Requirements get stable IDs (`FR-###`, `NFR-###`) with Given/When/Then acceptance criteria; screens get `SCR-##`; units (`U##`) cover requirements and screens; tests cite `FR-###/AC#`. Anything unresolved becomes a `Q-###` with an owner rather than a guess, and units that wait on it are marked `blocked`.

**UI first.** When the product has a frontend and a backend, the plan builds the frontend first on mock data and mock functions, behind the interface the backend implements later. You can show a working, styled app to a client or in your portfolio from the first two phases, client feedback arrives before a backend is built around the wrong screens, and visible progress keeps you going. Backend risks that could sink the idea still get an early spike.

**Mockups.** `docs/wireframes.html` is one self-contained file, styled from your brand and taste and filled with realistic content. It opens offline in any browser, with a screen index, clickable flows, desktop and mobile frames, a switcher for empty, loading, and error states, and presenter notes you can hide.

**Repository layout.** A new repo gets `docs/` for planning, `development/` for all source code (one folder per app). A root `README.md` and `AGENTS.md` tell people and agents what goes where. An existing repo is offered the layout; code is never moved without your yes.

**Learning and content plans (optional).** Once the plan is approved, the skill can write two personal files, tied to the phases and units:

- `docs/learning.md`: what you need to learn for this build, how deep, and which phase needs it first. It asks what you already know and leaves that out.
- `docs/content-creation.md`: ideas for Medium, LinkedIn, YouTube or another platform. It asks which platforms you want and how many pieces for each, then picks the parts of the project that few others could write about. Each idea has a title, a brief, the unit it comes from, and what to save while building.

Both are added to `.gitignore`, so they exist only on your machine; copy them somewhere safe. They are plans, not the finished work. Take them to a separate folder or repo and continue there: create-learning-repo turns the learning plan into a roadmap or repository, content-crafter writes the posts and articles, and video-studio makes the videos.

After planning, the same skill executes units one at a time (`check_plan.py --next`) and routes changes top-down through PRD → UI/UX → SPEC → plan before any code.

## Bundled helpers

| Script | What it does |
|---|---|
| `scripts/init_docs.py` | Creates the PRD, SPEC, plan README, numbered phase files, and with `--ui` the UI/UX doc and mockup template. `--layout` sets up `development/`, the root README section, and the agent rules; `--claude-md` adds that file; `--learning-plan` and `--content-plan` add the personal plans and their `.gitignore` lines. Never overwrites your files. |
| `scripts/check_plan.py` | Validates IDs, dependencies, requirement, acceptance-criteria and screen coverage, statuses, leftover placeholders, and that the mockups have every screen and load nothing from the network. Warns about units left blocked after their blocker is done, and personal plans that cite missing units or aren't ignored by Git. `--next` lists ready units; `--write` regenerates the status table and dependency graph. |

The checker proves the plan is traceable, not that the requirements or screens are right; your approval covers that.

## References

| Reference | Use |
|---|---|
| [Existing code](references/existing-code.md) | Mapping a repo before planning a change; offering the repository layout |
| [Clarify](references/clarify.md) | Question rounds, question bank (including look and feel), where answers go, when to stop |
| [PRD](references/prd.md) | Sections, requirement and AC format, NFRs, quality bar |
| [UI/UX guide](references/uiux-guide.md) | Screens, flows, visual style from your input, the screen format the checker parses, building the mockups |
| [SPEC](references/spec.md) | Sections, stack choice, client data interface, diagrams, decisions, rules for agents |
| [Plan](references/plan.md) | Size tiers, UI-first phases and the mock layer, units, dependencies, tests, the unit format the checker parses |
| [Examples](references/examples.md) | A bounded feature, a migration with an open decision, a plan blocked on a missing contract, a full-stack MVP built UI-first |
| [Execute and change](references/execute-and-change.md) | Running units, handling surprises and client feedback, changing requirements mid-build |
| [Learning and content plans](references/tracks.md) | What to ask, choosing topics and ideas, keeping the files out of Git |

The templates in `assets/` are sensible defaults; the size tier decides which sections to fill.
