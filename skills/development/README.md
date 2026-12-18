# Development Skills

Two complementary skills for building software with coding agents. Use either alone, or plan with spec-plan and then build each unit with lean-code.

| Skill | Use for | Typical output |
|---|---|---|
| [spec-plan](spec-plan/README.md) | Turning an idea or change into a PRD, UI/UX doc with mockups, technical SPEC and UI-first phased plan, then executing it unit by unit | `docs/PRD.md`, `docs/uiux.md`, `docs/wireframes.html`, `docs/SPEC.md`, `docs/plan/` with dependency-mapped units and test cases; a repo layout with code under `development/` |
| [lean-code](lean-code/README.md) | Writing, simplifying, scaffolding, refactoring or reviewing code in Python, TypeScript/Node, React, Solidity or Rust | The smallest correct diff; simplified code with a net line count; a scaffolded repo with CI, hooks and Docker; a severity-ordered review |

The skills reference each other by name only. spec-plan uses lean-code's stack defaults, scaffold (into `development/`) and verify commands when lean-code is installed, and otherwise falls back to asking the user about the stack.

## Installation

From this repository, preview or sync using the standard scripts:

```bash
uv run scripts/sync_all.py --dry-run
uv run scripts/sync_all.py
```

The skills operate in the user's target project. Their bundled references, assets and helper paths resolve relative to the installed skill directory.
