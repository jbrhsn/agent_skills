# Scaffolding

Contents: 1 Before running · 2 Command · 3 What each stack produces · 4 After scaffolding · 5 Combining stacks · 6 Existing repos · 7 Troubleshooting

## 1. Before running

Confirm with the user (ask; don't guess):

- **Stack** and **project name** (kebab-case).
- **python-ai:** LLM provider (`anthropic` or `openai`; other providers: scaffold one, then swap the SDK in `llm.py`), Python version (default 3.14).
- **react:** `vite` (SPA, separate back end) or `next` (SSR/SEO, full-stack). See `react.md` §1.
- **dapp:** web front end `vite`, `next` or `none`.
- **rust:** `--kind api` (axum service) or `--kind cli` (clap tool). The toolchain pin defaults to the installed `rustc` major.minor (`--rust` overrides it).
- Opt-outs: Docker, CI, git hooks are on by default (`--no-docker`, `--no-ci`, `--no-hooks`).
- Where: `--dir` (default: current directory). The target folder must not exist or must be empty. Some repos keep their plan in `docs/` and all code under `development/`; pass `--dir development` there.

Run with `--dry-run` first if the user wants to see the plan.

## 2. Command

```bash
uv run scripts/scaffold.py <stack> <name> [options]
uv run scripts/scaffold.py python-ai support-bot --llm anthropic
uv run scripts/scaffold.py node-api billing-api
uv run scripts/scaffold.py react admin-ui --flavor vite
uv run scripts/scaffold.py dapp token-sale --web next
uv run scripts/scaffold.py rust ledger-api --kind api
uv run scripts/scaffold.py rust log-grep --kind cli
```

The script wraps the official generators (`uv init`, `pnpm create vite`, `create-next-app`, `forge init`, `cargo init`) so framework files stay current, then overlays the templates in `assets/`, installs dependencies, and finishes by running format, lint, type check and tests. A green run means the project is ready to commit.

Requirements: git; `uv` (python-ai); Node.js 24+ and pnpm (node-api, react, dapp web); Foundry (dapp); rustup with Rust 1.100+ (rust; older Cargo ignores the dependency cooldown).

**What is downloaded, and where it goes.** Dependencies are declared in the project's manifest and installed where its package manager expects them, because the project's own tools, CI and Docker look there:

| Stack | Folder in the project | In Git |
|---|---|---|
| python-ai | `.venv/` | ignored |
| node-api, react, dapp web | `node_modules/` | ignored |
| dapp contracts | `contracts/lib/` | committed as submodule references, which is how Foundry pins them |
| rust | `target/` for builds; crate sources stay in Cargo's own `~/.cargo` | ignored |

Lockfiles are committed. Package managers also keep their usual shared cache in the home folder. Add a package with `uv add`, `pnpm add`, `forge install` or `cargo add`, never with a global install. In an existing repo, check that `.gitignore` covers the folder before the first install. If a toolchain is missing, tell the user and let them install it.

## 3. What each stack produces

All stacks: README with run commands, `.gitignore` with `.env`, `.env.example`, git hooks (prek), `.github/workflows/ci.yml` + `dependabot.yml` (7-day cooldown), multi-stage non-root Dockerfile with health check.

**python-ai** (uv, FastAPI, pydantic-settings, ruff, pyright strict, pytest)
```
src/<pkg>/main.py      create_app(llm=None) + lifespan builds LLMClient once; run() entry point
src/<pkg>/config.py    Settings: LLM_API_KEY, LLM_MODEL, LLM_MAX_TOKENS, LOG_LEVEL
src/<pkg>/llm.py       LLM Protocol + LLMClient (provider SDK, retries, timeout)
src/<pkg>/api.py       GET /health, POST /chat
tests/                 FakeLLM via create_app(llm=FakeLLM()); no network
```

**node-api** (Node 26, pnpm, Hono, zod, Biome, Vitest, TypeScript run natively by Node)
```
src/index.ts                 serve + graceful shutdown
src/app.ts                   createApp(deps): logger, secure headers, routes, error handler; AppType
src/config.ts                zod-validated env
src/features/notes/          example feature: routes.ts, service.ts (class), schema.ts
src/lib/errors.ts            NotFoundError
tests/app.test.ts            HTTP tests via app.request()
```

**react --flavor vite** (React 19, Vite 8, Tailwind v4, Biome, Vitest + Testing Library; nginx Dockerfile)
**react --flavor next** (Next.js 16 App Router, Turbopack, React Compiler, `output: "standalone"`, Tailwind v4, Biome, Vitest)

**dapp** (one repo)
```
contracts/    Foundry: solc pinned, optimizer, fuzz/invariant CI profile, fmt rules,
              forge-std + OpenZeppelin as submodules (remapped @openzeppelin/contracts/)
web/          (if --web) React app + wagmi/viem/TanStack Query, injected wallet connect,
              features/wallet/ConnectWallet, `pnpm generate` → typed ABIs/hooks from contracts
```

**rust --kind api** (axum 0.8, tokio, serde, thiserror, tracing, tower-http; clippy pedantic; distroless Dockerfile)
```
src/main.rs        config, tracing, serve with graceful shutdown; `healthcheck` mode for Docker
src/lib.rs         AppState + app(state) -> Router; tests call app() directly
src/config.rs      Config::from_env(): PORT, LOG_JSON (std only, fails at boot on bad values)
src/error.rs       AppError -> status codes in one IntoResponse
src/notes.rs       example feature: NoteText newtype parsed by serde, NoteService, handlers
tests/api.rs       HTTP tests via tower::ServiceExt::oneshot
```

**rust --kind cli** (clap derive, anyhow; no Dockerfile)
```
src/main.rs        argument parsing, I/O, errors with context
src/lib.rs         the logic as plain, unit-tested functions
tests/cli.rs       runs the built binary via CARGO_BIN_EXE_<name>
```

Both kinds also get `rust-toolchain.toml` (pinned major.minor), `clippy.toml`, `deny.toml`, `.cargo/config.toml` (crates younger than 24 h are not resolved; it is written before the first `cargo add`), `publish = false`, and a release profile. The hook runs `cargo fmt` only, through a global `prek` (the script prints how to install it if missing).

Package versions are resolved at scaffold time (latest releases at least 24 h old for pnpm projects), so they are always current. The generators themselves (`create-vite@latest`, `create-next-app@latest`) are fetched at their latest version, which the release-age guard does not cover; when the user needs a reproducible setup, run with `--dry-run` and pin the generator version in the printed commands.

## 4. After scaffolding

1. `cd <name>` and read the generated README.
2. Copy `.env.example` to `.env` and fill values (python-ai needs `LLM_API_KEY`, `LLM_MODEL`).
3. Rename or delete the example code (`features/notes`, `Counter.sol`, the page text) before building the first real feature.
4. First commit: `git add -A && git commit -m "chore: scaffold"`; hooks run on commit.
5. Push to GitHub; CI runs on the first PR.

## 5. Combining stacks

Full-stack with a separate API: scaffold each into a folder of one repo, e.g. `development/api/` (python-ai or node-api) and `development/web/` (react vite):

```bash
mkdir product && cd product && git init
uv run <skill>/scripts/scaffold.py react web --flavor vite --dir development
uv run <skill>/scripts/scaffold.py python-ai api --llm openai --dir development
```

When the target sits inside an existing git repository, the script skips `git init`, CI, and hook files on its own and says so: GitHub reads workflows and prek reads its config only at the repository root, so copies inside a subfolder would never run. Add one root CI workflow with a job per folder (`defaults.run.working-directory: development/web`; for a Rust folder also pass `rust-src-dir: development/api` to `setup-rust-toolchain` so it finds the toolchain file and cache) and one root `.pre-commit-config.yaml`; `assets/dapp/ci/web/` and `assets/dapp/hooks/web/` show a two-folder example of each. Run checks for every folder with `verify.py development`, which looks one level down.

## 6. Existing repos

Never run the scaffold over an existing project's code. A new, empty folder inside an existing repo is fine (§5). Otherwise copy only the pieces asked for from `assets/<stack>/` (e.g. `docker/Dockerfile`, `ci/dot_github/workflows/ci.yml`, `hooks/dot_pre-commit-config.yaml`; `dot_` means a leading dot), replacing `__NAME__`, `__PKG__`, `__PYTHON__`, `__NODE__`, `__RUST__` placeholders by hand.

## 7. Troubleshooting

| Symptom | Fix |
|---|---|
| `Scaffold failed at: <command>` | Read the command's output above the message. Fix the cause (missing tool, network, version resolution), delete the reported partial directory with the user's agreement, then rerun. |
| `ERR_PNPM_NO_MATURE_MATCHING_VERSION` | A dependency's newest version is < 24 h old. Wait, or add the package to `minimumReleaseAgeExclude` in `pnpm-workspace.yaml` for a vetted urgent fix. |
| `uv` can't download Python | Install it once: `uv python install 3.14`, or pass `--python` with an installed version. |
| `forge` not found | Install Foundry (`foundryup`), reopen the shell. |
| `cargo` not found | Install rustup (https://rustup.rs), reopen the shell. |
| `cargo add` fails with a publish-age error | The newest matching crate version is < 24 h old. Wait, or for a vetted urgent fix run `CARGO_RESOLVER_INCOMPATIBLE_PUBLISH_AGE=allow cargo add <crate>`. |
| Hooks didn't install | `uv run prek install` (Python) or `pnpm install` (runs `prepare`). |
| Next.js `tsc` errors about `LayoutProps`/`PageProps` | Run `pnpm typecheck` (it runs `next typegen` first), not bare `tsc`. |
