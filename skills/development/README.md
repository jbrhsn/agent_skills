# Development Skills

<p align="center">
  <img src="../../assets/readme/hero-development.svg" alt="Plan it well with spec-plan, build it lean with lean-code" width="100%">
</p>

Two complementary skills for building software with coding agents. Use either alone, or plan with spec-plan and then build each unit with lean-code.

<p align="center">
  <a href="spec-plan/README.md"><img src="../../assets/readme/card-spec-plan.svg" alt="spec-plan: Turns an idea into a PRD, styled mockups, a technical spec and a phased, UI-first plan." width="49%"></a>
  <a href="lean-code/README.md"><img src="../../assets/readme/card-lean-code.svg" alt="lean-code: Writes, simplifies, scaffolds and reviews code. The smallest correct diff wins." width="49%"></a>
</p>

<p align="center">
  <img src="../../assets/readme/diagram-development.svg" alt="Idea, spec-plan, units, lean-code, verified" width="100%">
</p>

| Skill | Use for | Typical output |
|---|---|---|
| [spec-plan](spec-plan/README.md) | Turning an idea or change into a PRD, UI/UX doc with mockups, technical SPEC and UI-first phased plan, then executing it unit by unit | `docs/PRD.md`, `docs/uiux.md`, `docs/wireframes.html`, `docs/SPEC.md`, `docs/plan/` with dependency-mapped units and test cases; a repo layout with code under `development/`; optional learning and content plans, ignored by Git |
| [lean-code](lean-code/README.md) | Writing, simplifying, scaffolding, refactoring or reviewing code in Python, TypeScript/Node, React, Solidity or Rust | The smallest correct diff; simplified code with a net line count; a scaffolded repo with CI, hooks and Docker; a severity-ordered review |

Each skill works alone, and neither names the other in what the agent reads. spec-plan tells the agent to look for an available skill that writes and scaffolds code; with lean-code installed, it uses lean-code's stack defaults and scaffold (into `development/`). Without one, it falls back to its own stack defaults and the framework's official starter.

## Installation

From this repository, preview or sync using the standard scripts:

```bash
uv run scripts/sync_all.py --dry-run
uv run scripts/sync_all.py
```

The skills operate in the user's target project. Their bundled references, assets and helper paths resolve relative to the installed skill directory.
