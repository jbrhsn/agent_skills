# Planning in an existing codebase

Do this before clarifying, so questions are informed by what already exists and you never ask what the code can answer.

Contents: 1 Map the codebase · 2 Record it · 3 Differences from a new project · 4 Existing docs/

## 1. Map the codebase (read, don't change)

Spend effort proportional to the change. For a small feature, only the touched area.

1. **Stack and commands:** manifests (`pyproject.toml`, `package.json`, `foundry.toml`, `go.mod`, Dockerfiles, CI workflows). Note how to install, run, test, lint, deploy. Run the test suite once to learn the baseline (record failures; don't fix them unasked).
2. **Structure:** top-level folders, entry points, how features are organized, where config and secrets come from.
3. **Domain:** main entities/models, API routes, background jobs, contracts. Grep for the nouns in the user's idea.
4. **Conventions:** naming, error handling, test style, patterns already used for similar features. New units must follow them (existing conventions win over `lean-code` defaults).
5. **Constraints and risks:** fragile or untested areas, outdated dependencies, TODO/FIXME hot spots, missing CI checks.
6. **Existing docs:** README, ADRs, AGENTS.md/CLAUDE.md, existing specs. Reuse, don't duplicate.

## 2. Record it

- SPEC §1 "Context and scope" gets a **Current system** summary: stack, structure, relevant modules with paths, baseline test status, conventions to follow (10-20 lines).
- SPEC §16 gets risks found (e.g. "billing module has no tests: U02 adds characterization tests before changes").
- PRD stays about the change: problem, users, requirements for the new behaviour. Existing behaviour that must not break becomes an NFR: `NFR-00X · Backwards compatibility: existing <API/flow> keeps working; regression suite passes.`

## 3. Differences from a new project

- No Foundation scaffold phase. Phase 1 starts with **safety units** when needed: characterization tests around code you'll change, feature flags, migration scaffolding.
- Units name real file paths found in §1; new files follow the existing layout.
- Verify commands are the repo's existing ones. If none exist, an early unit adds them.
- Data changes need migration and rollback steps and, for large tables, a backfill plan.
- Prefer additive changes behind a flag; remove old paths in a later unit once the new ones are proven.

## 4. Existing docs/ folder

Many repos already have `docs/` for other documentation. The skill only adds `docs/PRD.md`, `docs/SPEC.md` and `docs/plan/`. If any of those already exist:
- If it is a previous run of this skill: update it (follow `execute-and-change.md`); don't recreate.
- If it is unrelated content with the same name: ask the user where the new docs should go (e.g. `docs/specs/<feature>/`) and pass `--docs <path>` to both scripts.
