# Planning in an existing codebase

Do this before clarifying, so questions are informed by what already exists and you never ask what the code can answer.

Contents: 1 Map the codebase · 2 Record it · 3 Differences from a new project · 4 Existing docs/ · 5 Offering the repository layout

## 1. Map the codebase (read, don't change)

Spend effort proportional to the change. For a small feature, only the touched area.

1. **Stack and commands:** manifests (`pyproject.toml`, `package.json`, `foundry.toml`, `Cargo.toml`, `go.mod`, Dockerfiles, CI workflows). Note how to install, run, test, lint, deploy. Run the test suite once to learn the baseline (record failures; don't fix them unasked).
2. **Structure:** top-level folders, entry points, how features are organized, where config and secrets come from.
3. **Domain:** main entities/models, API routes, background jobs, contracts. Grep for the nouns in the user's idea.
4. **Conventions:** naming, error handling, test style, patterns already used for similar features. New units must follow them (existing conventions win over the defaults of any coding skill).
5. **Constraints and risks:** fragile or untested areas, outdated dependencies, TODO/FIXME hot spots, missing CI checks.
6. **Existing docs:** README, ADRs, AGENTS.md/CLAUDE.md, existing specs. Reuse, don't duplicate.

## 2. Record it

- SPEC §1 "Context and scope" gets a **Current system** summary: stack, structure, relevant modules with paths, baseline test status, conventions to follow (10-20 lines).
- SPEC §16 gets risks found (e.g. "billing module has no tests: U02 adds characterization tests before changes").
- PRD stays about the change: problem, users, requirements for the new behaviour. Existing behaviour that must not break becomes an NFR: `NFR-00X · Backwards compatibility: existing <API/flow> keeps working; regression suite passes.`

## 3. Differences from a new project

- No scaffold phase for code that already exists. Phase 1 starts with **safety units** when needed: characterization tests around code you'll change, feature flags, migration scaffolding.
- Units name real file paths found in §1; new files follow the existing layout.
- Verify commands are the repo's existing ones. If none exist, an early unit adds them.
- Data changes need migration and rollback steps and, for large tables, a backfill plan.
- Prefer additive changes behind a flag; remove old paths in a later unit once the new ones are proven.
- UI-first still applies to new screens whose backend doesn't exist yet; screens over endpoints that already work call them directly.
- For UI work, the existing product's look is the visual direction (uiux.md §7, Source: existing product) unless the user asks for a redesign.

## 4. Existing docs/ folder

Many repos already have `docs/` for other documentation. The skill only adds `docs/PRD.md`, `docs/uiux.md`, `docs/wireframes.html`, `docs/SPEC.md` and `docs/plan/`, plus `docs/learning.md` and `docs/content-creation.md` when the user wants them. If any of those already exist:
- If it is a previous run of this skill: update it (follow `execute-and-change.md`); don't recreate.
- If it is unrelated content with the same name: ask the user where the new docs should go (e.g. `docs/specs/<feature>/`) and pass `--docs <path>` to both scripts.

## 5. Offering the repository layout

New repos get the layout without asking: `docs/` for planning, and `development/<app>/` for code (`init_docs.py --layout`). An existing repo gets it offered once, after mapping, as its own decision, because moving code is never free.

- **Show the cost.** Name the folders that would move into `development/` and everything keyed to their paths: imports and path aliases, CI workflows, Dockerfiles and build contexts, deploy config, scripts, docs links.
- **Recommend from what you found.** A young repo with one app and little CI is cheap to move. A production service whose deploy pipelines, infrastructure code or other repos point at its paths usually isn't; recommend keeping its layout and putting only the planning in `docs/`.
- **If the user accepts,** the move is the first unit of phase 1 and nothing else: `git mv` only (history follows the files), path updates, and the full check green before and after. Never mix the move with feature work: a broken build would have two possible causes. Run `init_docs.py --layout` after the move unit is done.
- **If the user declines,** use `docs/` for planning, keep the real paths in units, and add only the plan pointer to `AGENTS.md`. Don't run `--layout`, whose rules would then contradict the repo. Record the choice as a decision.
- A repo that already has a `learnings/` or `content-creation/` folder keeps it; don't move or delete it. New learning and content plans are single files in `docs/` (`tracks.md`).
