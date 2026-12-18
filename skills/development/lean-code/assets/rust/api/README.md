# __NAME__

HTTP API in Rust __RUST__ (axum on tokio). The compiler version is pinned in `rust-toolchain.toml`; rustup installs it on first use.

## Run

```bash
cp .env.example .env
set -a && . ./.env && set +a
cargo run                       # http://localhost:8000/health
```

## Develop

```bash
cargo add <crate>               # runtime dependency (add only the features you use)
cargo add --dev <crate>         # test-only dependency
cargo test
cargo clippy --all-targets -- -D warnings
cargo fmt
```

New crate versions younger than 24 hours are not resolved (`.cargo/config.toml`). CI also runs `cargo deny check` (`deny.toml`): advisories, licenses, sources.

## Layout

- `src/main.rs`: process entry (config, logging, serve, graceful shutdown, `healthcheck` mode for Docker)
- `src/lib.rs`: `AppState` and `app(state) -> Router`; tests call `app` directly
- `src/config.rs`: settings from the environment, parsed once at startup
- `src/error.rs`: `AppError`, mapped to status codes in one place
- `src/notes.rs`: example feature (types, service, handlers): rename or delete it
- `tests/api.rs`: HTTP tests through `tower::ServiceExt::oneshot`, no server

## Docker

```bash
docker build -t __NAME__ .
docker run --env-file .env -p 8000:8000 __NAME__
```
