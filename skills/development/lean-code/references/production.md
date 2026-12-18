# Production readiness

Contents: 1 Checklist · 2 Docker · 3 CI (GitHub Actions) · 4 Git hooks (prek) · 5 Supply chain · 6 Observability · 7 Releases and environments

## 1. Checklist (every deployable service)

Use it to find gaps, not as a list to implement in one go. For "make this production ready", add what the service needs for its current users and risks (health checks, timeouts, config validation, logs, CI), and list the rest in the report as recommendations: rate limiting, `/ready`, or metrics on a service with no traffic are code nobody needs yet.

- [ ] Config only from env, validated at startup; `.env.example` committed; secrets in the platform's secret store.
- [ ] `GET /health` (liveness) and `/ready` (dependencies) endpoints.
- [ ] Graceful shutdown on SIGTERM; in-flight requests finish; pools close.
- [ ] Timeouts on every outbound call; bounded retries with backoff on idempotent calls only.
- [ ] Input validated at the edge; consistent error format; no stack traces to clients.
- [ ] Structured logs to stdout; no secrets/PII in logs.
- [ ] Lint, format, type check and tests pass in CI on every PR; main is protected.
- [ ] Lockfile committed; reproducible installs (`uv sync --locked`, `pnpm install --frozen-lockfile`, `cargo build --locked`).
- [ ] Container runs as non-root, from a slim pinned base, with a health check.
- [ ] DB migrations are versioned and run as a separate deploy step.
- [ ] CORS restricted; security headers set; rate limiting at the edge.
- [ ] Dependency and action updates automated (Dependabot/Renovate) with a cooldown.

## 2. Docker

Rules: multi-stage (build deps never reach the runtime image); slim/distroless base pinned to a major line (`python:3.14-slim-trixie`, `node:26-slim`), never `latest`; install from the lockfile with a cache mount; copy dependency manifests before source for layer caching; run as a non-root user; `HEALTHCHECK`; one process per container; config via env, not baked-in files; `.dockerignore` excludes `.git`, `.venv`, `node_modules`, `.env`, tests and caches.

Templates (copy and adapt):

| Stack | File | Shape |
|---|---|---|
| Python (uv) | `assets/python-ai/docker/Dockerfile` | uv binary copied from `ghcr.io/astral-sh/uv`, `uv sync --locked --no-dev --no-editable` in builder, copy only `.venv` to runtime |
| Node API | `assets/node-api/docker/Dockerfile` | `pnpm install --prod --frozen-lockfile --ignore-scripts`, run `node src/index.ts` (type stripping, no build) |
| Vite SPA | `assets/react/vite/docker/Dockerfile` | build with Node, serve `dist/` with nginx + SPA fallback |
| Next.js | `assets/react/next/docker/Dockerfile` | `output: "standalone"`, copy `.next/standalone` + static, run `node server.js` |
| Rust API | `assets/rust/docker/Dockerfile` | `cargo build --release --locked` with registry and `target/` cache mounts, copy the one binary to `gcr.io/distroless/cc-debian13:nonroot`; `HEALTHCHECK` runs `app healthcheck` (no shell or curl in distroless). Use cargo-chef when CI builders have no persistent cache |

Add a `compose.yaml` only when the service needs local dependencies (Postgres, Redis); don't add one for a single container.

## 3. CI (GitHub Actions)

Every template ships `.github/workflows/ci.yml` with:

- triggers: `pull_request` and `push` to `main`;
- `permissions: contents: read` (least privilege) and `concurrency` that cancels superseded runs;
- toolchain setup with caching (`astral-sh/setup-uv`, `pnpm/action-setup` + `actions/setup-node` with `cache: pnpm`, `foundry-rs/foundry-toolchain`, `actions-rust-lang/setup-rust-toolchain`, which reads `rust-toolchain.toml`);
- the same commands developers run: lint, format check, type check, tests (and `forge build --sizes`, `forge test` for contracts; `cargo fmt --check`, `cargo clippy --all-targets --locked -- -D warnings`, `cargo test --locked` plus a `cargo deny check` job for Rust).

Pin third-party actions to a full commit SHA with a version comment (`uses: org/action@<sha> # v1.2.3`) in production repos; the templates pin `setup-uv` this way (its README does) and use major tags for GitHub's own actions. Dependabot (`.github/dependabot.yml`, included) keeps both current. Add deploy workflows separately, gated on CI and protected environments.

## 4. Git hooks (prek)

One hook runner for every stack: **prek** reads the standard `.pre-commit-config.yaml`, is a single Rust binary, and is installed as a dev dependency (`uv add --dev prek` / `pnpm add -D @j178/prek`) so versions are locked with the project. Hooks call the project's own tools (`repo: local`, `uv run ruff`, `pnpm exec biome`, `forge fmt`, `cargo fmt`) so hook and CI versions never drift. Rust hooks run `cargo fmt` only: clippy compiles the crate, which is too slow for a commit hook. Keep hooks fast (format + lint on staged files); type checks and tests belong in CI.

Install once per clone: `uv run prek install` (Python) or automatically via the `prepare` script (Node). Run everything manually: `prek run --all-files`.

## 5. Supply chain

- pnpm: `minimumReleaseAge: 1440` in `pnpm-workspace.yaml` (default from pnpm 11); dependency build scripts blocked unless allow-listed; `--ignore-scripts` in Docker installs.
- uv: `uv sync --locked` everywhere; review `uv.lock` diffs; `uv tree --outdated` before upgrades.
- Cargo (1.100+): `[registry] global-min-publish-age = "24 hours"` in `.cargo/config.toml` (off by default; versions already in `Cargo.lock` are unaffected); `--locked` in CI and Docker; `cargo deny check` in CI for advisories, licenses, duplicate crates and unknown sources (`deny.toml`).
- Dependabot `cooldown` so fresh releases wait a few days before PRs open.
- `pnpm audit --prod` / `uvx pip-audit` (or GitHub's dependency review) in CI for services exposed to the internet.
- Secret scanning on the repo (GitHub secret scanning or `gitleaks` in CI).

## 6. Observability

Start with structured logs plus health checks. Add, when the service has real traffic: error tracking (Sentry or equivalent), metrics (request rate, error rate, latency p95, plus LLM tokens/cost for AI apps), and OpenTelemetry tracing once more than one service is involved. Add these through one setup module at the composition root, not sprinkled through features.

## 7. Releases and environments

- Trunk-based: short-lived branches, PRs into `main`, CI required.
- Environments: local → staging → production with the same image promoted between them; only config differs.
- Version with git tags; changelog from commit messages (Conventional Commits) if the team wants automation.
- Database and contract changes are backwards compatible for one release (expand → migrate → contract).
