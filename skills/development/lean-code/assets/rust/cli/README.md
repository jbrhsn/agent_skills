# __NAME__

Command-line tool in Rust __RUST__ (clap). The compiler version is pinned in `rust-toolchain.toml`; rustup installs it on first use.

## Run

```bash
cargo run -- <file>             # during development
cargo install --path .          # put the binary on your PATH
__NAME__ --help
```

## Develop

```bash
cargo add <crate>               # runtime dependency (add only the features you use)
cargo test
cargo clippy --all-targets -- -D warnings
cargo fmt
```

New crate versions younger than 24 hours are not resolved (`.cargo/config.toml`). CI also runs `cargo deny check` (`deny.toml`): advisories, licenses, sources.

## Layout

- `src/main.rs`: argument parsing (clap derive), I/O and error reporting (anyhow with context)
- `src/lib.rs`: the logic as plain functions, unit-tested in place; the `count` example is a placeholder
- `tests/cli.rs`: runs the built binary end to end
