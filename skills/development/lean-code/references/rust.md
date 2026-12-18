# Rust

Contents: 1 Toolchain · 2 Commands · 3 Layout · 4 Cargo.toml essentials · 5 Ownership without fighting the compiler · 6 Idioms · 7 Structs, traits and fakes · 8 Errors · 9 Async · 10 HTTP API (axum) · 11 Data and outbound calls · 12 CLI tools · 13 Testing · 14 Logging · 15 unsafe and performance

## 1. Toolchain

| Concern | Choice | Notes |
|---|---|---|
| Compiler | **rustup**, stable 1.100 (edition 2024) | Pin `major.minor` in `rust-toolchain.toml` so laptops, CI and Docker build with the same compiler; bump it on purpose |
| Build, deps, tests | **cargo** | `cargo add`/`cargo remove`, never hand-edit version numbers you didn't check |
| Format / lint | **rustfmt** / **clippy** (`pedantic` on, a few noisy lints off) | CI runs clippy with `-D warnings` |
| Async runtime | **tokio** | The ecosystem default; don't mix runtimes |
| HTTP server | **axum 0.8** + **tower-http** | 0.9 is in development; path syntax is `/{id}` since 0.8 |
| Serialization | **serde** (+ `serde_json`) | |
| Errors | **thiserror 2** (typed) / **anyhow** (binaries only) | §8 |
| Logging | **tracing** + `tracing-subscriber` | §14 |
| HTTP client | **reqwest 0.13** (rustls by default) | |
| Database | **sqlx 0.9** (Postgres by default) | Ask first (§11) |
| CLI parsing | **clap** (derive) | |
| Supply chain | Cargo's `global-min-publish-age`, **cargo-deny** in CI | `production.md` §5 |
| Git hooks | **prek** | `cargo fmt` only; clippy runs in CI |

Rust is the right stack for CPU-heavy work, long-running services that need low and predictable latency or memory, CLIs shipped as one binary, and code that has to be very hard to break. For an LLM-heavy service, prefer the Python stack: there is no official Anthropic Rust SDK, and every AI framework lands in Python first.

## 2. Commands

```bash
cargo new my-app                          # binary crate; add src/lib.rs (see §3)
cargo add axum serde --features serde/derive
cargo add --dev tower --features util
cargo run                                 # cargo run -- <args> for CLIs
cargo test                                # unit, integration and doc tests
cargo clippy --all-targets -- -D warnings
cargo fmt                                 # CI: cargo fmt --check
cargo build --release --locked            # CI/Docker: fail if Cargo.lock is stale
cargo update -p serde                     # targeted upgrade
cargo tree -d                             # duplicate versions in the graph
```

Commit `Cargo.lock` for applications (always) and libraries (recommended since 2023). `--locked` in CI and Docker makes a stale lockfile an error instead of a silent re-resolve.

## 3. Layout

```
my-app/
├── Cargo.toml  Cargo.lock  rust-toolchain.toml  clippy.toml  deny.toml  .cargo/config.toml
├── src/
│   ├── main.rs      # thin: config, logging, wiring, run
│   ├── lib.rs       # the crate's API: everything tests need
│   ├── config.rs
│   ├── error.rs
│   └── notes.rs     # one module per feature; notes/{routes.rs, service.rs} when it grows
└── tests/           # integration tests: use my_app::...
```

- **Split `main.rs` and `lib.rs` from the start.** Integration tests in `tests/` can only import a library crate; a binary-only crate forces every test into `main.rs` or into running the binary.
- **Feature modules, not layer modules** (`notes.rs`, `billing.rs`, not `handlers.rs`, `models.rs`). For a module with children use `notes.rs` + `notes/`, not `notes/mod.rs`: many files named `mod.rs` are hard to tell apart in an editor.
- **Visibility:** private by default, `pub(crate)` for crate-internal sharing, `pub` only for what tests or other crates use. Don't re-export (`pub use`) to flatten paths unless you are publishing a library.
- **One crate until a second one is real.** Move to a workspace (`crates/<name>/`) when you have a second binary, a crate another project depends on, or compile times you have measured. Then share `[workspace.dependencies]` and `[workspace.lints]`, and put `lints.workspace = true` in every member (it is not inherited implicitly).

## 4. Cargo.toml essentials

The scaffold appends this (see `assets/rust/cargo-lints.toml`) and sets `publish = false`:

```toml
[lints.rust]
unsafe_code = "forbid"

[lints.clippy]
pedantic = { level = "warn", priority = -1 }
missing_errors_doc = "allow"
missing_panics_doc = "allow"
must_use_candidate = "allow"
needless_pass_by_value = "allow" # axum extractors are taken by value
unused_async = "allow"           # axum handlers must be async
dbg_macro = "warn"
print_stderr = "warn"
print_stdout = "warn"
todo = "warn"
unimplemented = "warn"
unwrap_used = "warn"             # clippy.toml: allow-unwrap-in-tests = true

[profile.release]
codegen-units = 1
lto = "thin"
strip = "symbols"
```

`pedantic` catches real problems (lossy casts, needless clones, missing `#[must_use]` on builders) at the price of some noise; allow a noisy lint for the crate in `Cargo.toml` with a reason, and allow one occurrence with `#[expect(clippy::lint, reason = "...")]`, which warns when it stops being needed. Never `#![allow(clippy::pedantic)]` wholesale. `print_stdout` pushes services to `tracing`; CLIs write their output through `io::stdout().lock()` (§12).

Dependency features: add only the features you use (`tokio` with `macros,rt-multi-thread,net,signal`, not `full`; `default-features = false` when the defaults pull in what you don't need). Every feature is code you compile on every clean build.

## 5. Ownership without fighting the compiler

Small models lose the most time here. Decide by these defaults:

- **Functions borrow, structs own.** Parameters take `&str`, `&[T]`, `&T`; struct fields hold `String`, `Vec<T>`, `T`. Return owned values. Take ownership in a parameter only when the function stores or consumes the value.
- **Clone when it is cheap or off the hot path.** Cloning a small `String` once per request is fine and far better than a lifetime parameter threaded through five types. Measure before removing clones.
- **Lifetimes in structs are a last resort.** If a struct needs `<'a>`, first ask whether it should own the data. Borrowing structs are for parsers and iterators over a buffer, not for services.
- **Shared state across tasks: `Arc<T>`**, with interior mutability inside `T` only for what changes (`RwLock`, `Mutex`, atomics, or a database). Don't reach for `Rc<RefCell<T>>` to get past a borrow error: it moves the check to runtime and the panic to production. Restructure instead: split the struct, pass the piece that is needed, or return a value instead of mutating through two references.
- **When the borrow checker refuses, the usual fixes are:** end the borrow earlier (a smaller block, or copy the value out), index or look up again instead of holding a reference across a mutation, or collect into a `Vec` first and then mutate.

## 6. Idioms

- Make invalid states unrepresentable: newtypes for ids and validated strings (`struct Email(String)` with `TryFrom<String>`), enums for states, `Option` instead of sentinel values. Parse at the edge, then trust the type (`#[serde(try_from = "String")]` runs the check during deserialization).
- Guard clauses with `let ... else { return ...; }` and let-chains (`if let Some(x) = a && x > 0`, edition 2024) instead of nested `if let`.
- Iterators and `?` over index loops and manual `match` on every `Result`.
- `impl Trait` in argument position for one-off genericity (`fn total(items: impl IntoIterator<Item = Money>)`); a named generic only when the type appears twice.
- std before crates: `LazyLock`/`OnceLock` (not `lazy_static`/`once_cell`), `std::sync::mpsc` for simple threads, `std::io::IsTerminal`, `std::time::Duration`.
- `#[derive(Debug)]` on every type; `Clone`, `PartialEq`, `Default` when they make sense. Implement `Display` for user-facing text, never parse `Debug` output.
- Avoid: `unwrap()` outside tests (use `?`, or `expect("why this cannot fail")` for a real invariant), `as` casts between numeric types (use `From`/`TryFrom`), `macro_rules!` for what a function or generic does, `Box<dyn Error>` in library APIs, glob imports outside tests, `#[allow]` without a reason.

Lean vs bloated:

```rust
// bloated
fn get_active_emails(users: &Vec<User>) -> Vec<String> {
    let mut result = Vec::new();
    for i in 0..users.len() {
        if users[i].is_active == true {
            result.push(users[i].email.clone());
        }
    }
    return result;
}

// lean
fn active_emails(users: &[User]) -> Vec<&str> {
    users.iter().filter(|u| u.is_active).map(|u| u.email.as_str()).collect()
}
```

## 7. Structs, traits and fakes

Rust has no classes; the "class" of `principles.md` §3 is a struct with an `impl` block, holding its dependencies, built once in `main` and passed in.

```rust
pub struct InvoiceService {
    db: Arc<dyn InvoiceStore>,
    mailer: Arc<dyn Mailer>,
}

impl InvoiceService {
    pub fn new(db: Arc<dyn InvoiceStore>, mailer: Arc<dyn Mailer>) -> Self {
        Self { db, mailer }
    }

    pub async fn send(&self, id: InvoiceId) -> Result<(), InvoiceError> {
        let invoice = self.db.get(id).await?.ok_or(InvoiceError::NotFound(id))?;
        self.mailer.send(&invoice.customer_email, &render_invoice(&invoice)).await?;
        Ok(())
    }
}
```

- **A trait only at a boundary you fake in tests** (database, mailer, LLM, clock) or with a real second implementation. A trait with one implementation and no fake is bloat; use the concrete struct.
- **Fakes through `Arc<dyn Trait>`.** Native `async fn` in traits can't be called through `dyn` yet (a 2026-27 language goal), so put `#[async_trait::async_trait]` on traits you need as `dyn`. It costs one allocation per call, irrelevant next to the I/O behind it. Generics (`InvoiceService<S: InvoiceStore>`) avoid that but spread type parameters through `AppState` and every handler; use them in libraries and measured hot paths, not in application wiring. When dyn-compatible async traits stabilize, drop the macro.
- **Pure logic is a free function** (`render_invoice`), not a method, so it is tested without building the struct.
- No `new()` that does I/O; connect in an `async fn connect(...) -> Result<Self>` or in `main`. If `new()` takes no arguments, derive or implement `Default` instead (clippy asks for it).
- Composition over trait inheritance; no "manager" structs without state.

## 8. Errors

- **Typed errors with `thiserror`** for every module other code matches on: one enum per feature or adapter (`InvoiceError`, `StoreError`), variants named for what happened, `#[from]` only for sources that convert one-to-one.
- **`anyhow` only in binaries**: `main`, CLI commands, scripts, tests. Add context at each step (`.with_context(|| format!("reading {}", path.display()))?`). Never return `anyhow::Error` from library code; callers can't match on it.
- **One edge type for HTTP.** `AppError` implements `IntoResponse` and maps each variant to a status code in one `match`. Domain errors convert into it with `From`. 5xx variants log the source with `tracing::error!` and return a generic message; never send internal error text to clients.
- **Panics are for bugs**, not for input, I/O or the network. A panic in a tokio task kills that task, not the process, so a panicking handler fails silently under load.
- Expected absence is `Option`, not an error; map it to `NotFound` at the edge (`.ok_or(AppError::NotFound("note"))`).

## 9. Async

- **tokio, with only the features you use.** `#[tokio::main]` in binaries; libraries take no runtime features beyond what they need and never start a runtime.
- **Never block the runtime.** CPU-heavy work (hashing passwords, parsing large files, image work) and blocking calls (`std::fs` in hot paths, sync DB drivers) go in `tokio::task::spawn_blocking`. Use `tokio::fs` and `tokio::time::sleep`, never `std::thread::sleep`.
- **Every outbound call gets a timeout** (`tokio::time::timeout`, or the client's own setting).
- **Bounded fan-out:** a `JoinSet` with a `Semaphore`, not one `tokio::spawn` per item of an unbounded list. Collect `JoinSet` results and propagate errors; a dropped `JoinHandle` hides failures.
- **Locks:** `std::sync::Mutex`/`RwLock` are fine when the guard never crosses an `.await` (clippy's `await_holding_lock` catches it); use `tokio::sync::Mutex` only when it must. Prefer message passing (`mpsc` to one owner task) over a lock that many tasks contend for.
- **Shutdown:** stop accepting on SIGTERM and Ctrl-C, let in-flight requests finish (`axum::serve(...).with_graceful_shutdown(signal)`), then drop pools. Tasks that must stop take a `CancellationToken` (`tokio-util`).

## 10. HTTP API (axum)

- **`app(state) -> Router` in `lib.rs`.** `main.rs` reads config, builds `AppState` (services in `Arc`s), and serves; tests call `app` with fakes. No global state, no `lazy_static` clients.
- **Handlers stay 1-5 lines:** extract, call a service, return. Business rules live in services and plain functions.
- **Extractors validate.** `Json<T>` rejects malformed or invalid bodies with 4xx before the handler runs; put the rules in the types (§6) so there is nothing left to re-check. `Json` (the body) must be the last extractor.
- **One `AppError`** (§8) as the handler error type: `async fn get(...) -> Result<Json<Note>, AppError>`.
- **Middleware from `tower-http`:** `TraceLayer` always; add `TimeoutLayer`, `CorsLayer` (explicit origins), `RequestBodyLimitLayer` and `CompressionLayer` when the service is public. Don't write middleware tower-http already has.
- **Health:** `GET /health` with no dependencies; add `/ready` that checks the database once there is one.
- **Auth:** ask the user (sessions, JWT, or a provider). Use a maintained crate (`jsonwebtoken`, `axum-login`, the provider's SDK); never hand-roll crypto or token parsing.

## 11. Data and outbound calls

- **Database:** ask the user before adding one. Default: PostgreSQL with **sqlx 0.9**. `query!`/`query_as!` check SQL against the schema at compile time; commit the `.sqlx/` folder from `cargo sqlx prepare` so CI builds offline (`SQLX_OFFLINE=true`). Migrations live in `migrations/` and run as a separate deploy step (`sqlx migrate run`), not at boot. One `PgPool` built in `main`, queries inside a repository struct per aggregate behind a trait (§7). Reach for an ORM (SeaORM, Diesel) only if the team asks.
- **HTTP client:** one `reqwest::Client` built at startup with `.timeout(...)` and `.connect_timeout(...)`, stored in the adapter struct and cloned (it is an `Arc` inside). Never build a client per request. Deserialize responses into typed structs at the adapter boundary.
- **LLM calls from Rust:** keep them in one adapter struct behind a trait, calling the provider's HTTP API with `reqwest` and typed request/response structs. Community SDK crates are unofficial; ask before adopting one.

## 12. CLI tools

- `clap` derive: a `Cli` struct (subcommands as an enum) with doc comments as help text. `#[command(version, about)]`.
- `main` returns `anyhow::Result<()>`: errors print with their context chain and exit non-zero. Logic lives in `lib.rs` as plain functions that take data, not paths or `stdin`, so they are unit-testable.
- Write output through a locked handle (`let mut out = io::stdout().lock(); writeln!(out, ...)?;`): faster for many lines, and a closed pipe (`| head`) returns an error instead of panicking like `println!`.
- Progress and diagnostics go to stderr (via `tracing` or `eprintln!` with a reason in `#[expect]`), results to stdout, so the tool composes in pipes.
- Distribute with `cargo install --path .` or release binaries built in CI; no Docker image for a CLI.

## 13. Testing

```rust
#[tokio::test]
async fn missing_note_returns_404() {
    let (status, body) = send(&app(AppState::default()), get("/notes/42")).await;
    assert_eq!(status, StatusCode::NOT_FOUND);
    assert_eq!(body, json!({ "error": "note not found" }));
}
```

- **Unit tests next to the code** in `#[cfg(test)] mod tests` (they can reach private functions); **integration tests in `tests/`** through the library's public API.
- **HTTP through the router, no server:** `tower::ServiceExt::oneshot` on the `Router` (dev-dependency `tower` with `util`); read the body with `axum::body::to_bytes`. See `assets/rust/api/tests/api.rs`.
- **CLIs end to end** with `std::process::Command` on `env!("CARGO_BIN_EXE_<name>")`; no extra crate needed.
- **Fakes, not mocks:** a small in-memory struct implementing the boundary trait, passed into `AppState`. Mocking crates (`mockall`) test call sequences, not behaviour.
- Table tests: a slice of `(input, expected)` tuples in one test, or a small macro-free loop. Property tests (`proptest`) for parsers and money math; snapshot tests (`insta`) for large outputs. Add each when it pays, not up front.
- Database tests against a real Postgres (`#[sqlx::test]` creates an isolated database per test). Keep them in `tests/` and skip them when `DATABASE_URL` is unset.
- `cargo test` is the default runner. Switch to `cargo nextest run` when the suite gets slow (it runs tests in parallel processes); it doesn't run doctests, so keep `cargo test --doc` in CI.

## 14. Logging

- `tracing` macros with fields, not formatted strings: `tracing::info!(order_id = %id, "order paid")`.
- Configure once in `main`: `tracing_subscriber::fmt().with_env_filter(EnvFilter::from_default_env())`, `.json()` in production (the scaffold switches on `LOG_JSON`). Levels come from `RUST_LOG` (`info,tower_http=debug`).
- `TraceLayer` logs every request; add `#[tracing::instrument(skip(self, secret_arg))]` to boundary functions (adapter calls, jobs), not to every function. `skip` anything large or secret.
- Libraries emit `tracing` events and never install a subscriber.

## 15. unsafe and performance

- **`unsafe_code = "forbid"`** in application crates. If a measured need or FFI requires `unsafe`, isolate it in one small module that `#[allow]`s it, give each block a `// SAFETY:` comment stating the invariant, and run that module's tests under Miri (`cargo +nightly miri test`).
- **Performance:** release builds are already fast; correct and simple first. Measure before optimizing (`cargo build --release` plus a benchmark with `divan` or `criterion`, or a profiler such as `samply`). Free wins: avoid allocating in hot loops (`with_capacity`, reuse buffers, `&str` over `String`), iterate instead of collecting into intermediate `Vec`s, and batch I/O.
- **Compile times** are the real cost of Rust's dependencies: check `cargo build --timings` before adding a heavy crate, keep features minimal, and prefer one crate per concern.
