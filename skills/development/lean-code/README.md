# Lean Code

Rules, references and scaffolds for writing the least code that is correct, typed, tested and deployable in Python (uv, FastAPI), TypeScript/Node.js (pnpm, Hono), React (Vite or Next.js) and Solidity (Foundry).

## Approach

`SKILL.md` states the outcome (the least code that is correct, typed, tested, and deployable, with verification green), what good code looks like, nine opinionated defaults each with its reason, the mediocre moves to avoid, and a load map that routes each task to the one or two references it needs. Two hard rules: no secrets in code, logs, or git, and a task is done only when `verify.py` exits 0. In an existing codebase, its conventions win; migrations are proposed separately.

## Bundled helpers

| Script | What it does | Result |
|---|---|---|
| `scripts/scaffold.py <stack> <name>` | Runs the official generator (`uv init`, `create-vite`, `create-next-app`, `forge init`), overlays the templates in `assets/<stack>/`, installs dependencies, and runs format, lint, type check and tests. `--dry-run` prints the plan. Inside an existing git repo it skips `git init`, CI, and hooks, which only work at the repo root. | Exits non-zero naming the failing command and any partial directory; it never deletes anything. |
| `scripts/verify.py [path]` | Detects Python, Node and Foundry projects at the path and one level down, and runs their lint, format, type and test checks. | `0` green, `1` a check failed, `2` incomplete (a tool is missing or a project defines no checks). Only `0` counts as done. |

Stacks: `python-ai` (FastAPI service with an LLM adapter class), `node-api` (Hono + zod), `react` (`--flavor vite|next`), `dapp` (Foundry contracts plus an optional wagmi/viem web app). Every stack ships CI, Dependabot with a cooldown, prek git hooks and a non-root multi-stage Dockerfile, each skippable with `--no-ci`, `--no-hooks`, `--no-docker`.

## References

| Reference | Use |
|---|---|
| [Principles](references/principles.md) | Cross-language rules: structure, classes vs functions, errors, config, logging, testing, bloat patterns |
| [Python](references/python.md) | uv, ruff, pyright, FastAPI, async, LLM apps |
| [TypeScript](references/typescript.md) | Node, pnpm, Biome, Vitest, type idioms |
| [Node API](references/node-api.md) | Hono service structure and patterns |
| [React](references/react.md) | Vite vs Next.js, components, state, data fetching |
| [Solidity](references/solidity.md) | Foundry, OpenZeppelin, security checklist, gas, upgradeability |
| [Scaffolding](references/scaffolding.md) | Scaffold options, outputs, combining stacks, troubleshooting |
| [Production](references/production.md) | Readiness checklist, Docker, CI, hooks, supply chain, observability |
| [Review](references/review.md) | Review and refactor process, severity checklist, report format |

## Maintenance

The references name current tool versions (Python, Node, Solidity, framework majors). They were checked on the `metadata.updated` date in `SKILL.md`; refresh them and bump that date together. Scaffold dependencies resolve at run time, but `create-vite@latest` and `create-next-app@latest` are fetched unpinned, so generator changes can break the overlay; rerun each stack's dry run and a real scaffold after a generator major release.
