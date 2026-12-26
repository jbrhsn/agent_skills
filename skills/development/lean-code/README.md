# Lean Code

<p align="center">
  <img src="../../../assets/readme/hero-lean-code.svg" alt="The least code that's correct: typed, tested, deployable and nothing extra" width="100%">
</p>

Rules, references and scaffolds for writing the least code that is correct, typed, tested and deployable in Python (uv, FastAPI), TypeScript/Node.js (pnpm, Hono), React (Vite or Next.js), Solidity (Foundry) and Rust (Cargo, axum, clap).

## Approach

<p align="center">
  <img src="../../../assets/readme/diagram-lean-code.svg" alt="Pin down the task, search for reuse, plan the smallest diff, write, subtract, verify and report" width="100%">
</p>

`SKILL.md` states the outcome (the least code that is correct, typed, tested, and deployable), what good code looks like, and a six-step workflow built for small models: pin down the task, search for code to reuse before writing, plan the smallest diff, write, run a yes/no subtraction pass over the diff, then verify and report, with ideas parked in a "Not added" list instead of the code. It adds a table for sizing the structure to the task, nine opinionated defaults each with its reason, the ten kinds of bloat models add most, and a load map that routes each task to the one or two references it needs. Two hard rules: no secrets in code, logs, or git, and no task is done without `verify.py` passing or failing only where it failed before the change. In an existing codebase, its conventions win; migrations are proposed separately.

## Bundled helpers

| Script | What it does | Result |
|---|---|---|
| `scripts/scaffold.py <stack> <name>` | Runs the official generator (`uv init`, `create-vite`, `create-next-app`, `forge init`, `cargo init`), overlays the templates in `assets/<stack>/`, installs dependencies, and runs format, lint, type check and tests. `--dry-run` prints the plan. Inside an existing git repo it skips `git init`, CI, and hooks, which only work at the repo root. | Exits non-zero naming the failing command and any partial directory; it never deletes anything. |
| `scripts/verify.py [path]` | Detects Python, Node, Foundry and Cargo projects at the path and one level down (a Cargo workspace's members once, through the workspace), and runs the lint, format, type and test checks each project configures; tools a project doesn't use are listed as N/A, so an existing repo is never pushed into repo-wide reformatting. | `0` green, `1` a check failed, `2` incomplete (a tool is missing, tests exist that can't be run, or a project defines no checks). |

Stacks: `python-ai` (FastAPI service with an LLM adapter class), `node-api` (Hono + zod), `react` (`--flavor vite|next`), `dapp` (Foundry contracts plus an optional wagmi/viem web app), `rust` (`--kind api`: axum on tokio; `--kind cli`: clap; both with pedantic clippy, a pinned toolchain, a 24 h crate cooldown and cargo-deny in CI). Every stack ships CI, Dependabot with a cooldown, prek git hooks and a non-root multi-stage Dockerfile (not for a Rust CLI, which ships as a binary), each skippable with `--no-ci`, `--no-hooks`, `--no-docker`.

## External dependencies

Writing, simplifying and reviewing code downloads nothing by itself. Two scripts can:

- **`scaffold.py`** downloads the official generator and the packages of the stack you confirmed, from PyPI, npm, crates.io or GitHub. `--dry-run` shows the commands first.
- **`verify.py`** runs your project's own checks, and `uv`, `cargo` or `forge` may fetch declared packages that are missing.

These packages belong to your project, so they go where its tools expect them and not into `assets/tools/`:

| Stack | Folder in the project | In Git |
|---|---|---|
| `python-ai` | `.venv/` | ignored |
| `node-api`, `react`, `dapp` web | `node_modules/` | ignored |
| `dapp` contracts | `contracts/lib/` | committed as submodule references, which is how Foundry pins them |
| `rust` | `target/` | ignored |

The scaffold writes the `.gitignore` entries. `uv`, `pnpm` and Cargo also keep their normal shared caches in your home folder. The toolchains (`uv`, Node with `pnpm`, Foundry, Rust) are yours to install; the skill never installs them.

## References

| Reference | Use |
|---|---|
| [Principles](references/principles.md) | Cross-language rules: structure, classes vs functions, errors, config, logging, testing, and the bloat catalog with before/after code |
| [Examples](references/examples.md) | The workflow applied to a feature, a bug fix and a cleanup, with what was rejected and why |
| [Python](references/python.md) | uv, ruff, pyright, FastAPI, async, LLM apps |
| [TypeScript](references/typescript.md) | Node, pnpm, Biome, Vitest, type idioms |
| [Node API](references/node-api.md) | Hono service structure and patterns |
| [React](references/react.md) | Vite vs Next.js, components, state, data fetching |
| [Solidity](references/solidity.md) | Foundry, OpenZeppelin, security checklist, gas, upgradeability |
| [Rust](references/rust.md) | Cargo, clippy, ownership defaults, traits and fakes, errors, tokio, axum, sqlx, CLIs, testing |
| [Scaffolding](references/scaffolding.md) | Scaffold options, outputs, combining stacks, troubleshooting |
| [Production](references/production.md) | Readiness checklist, Docker, CI, hooks, supply chain, observability |
| [Review](references/review.md) | Review mode, simplify mode (dead-code tools per stack, ordered moves, net line count), refactoring moves, report format |

## Maintenance

The references name current tool versions (Python, Node, Solidity, Rust, framework majors). They were checked on the `metadata.updated` date in `SKILL.md`; refresh them and bump that date together. Scaffold dependencies resolve at run time, but `create-vite@latest` and `create-next-app@latest` are fetched unpinned, so generator changes can break the overlay; rerun each stack's dry run and a real scaffold after a generator major release. The Rust templates target axum 0.8; when axum 0.9 ships, rerun a real `rust --kind api` scaffold, since `cargo add` will pick it up.
