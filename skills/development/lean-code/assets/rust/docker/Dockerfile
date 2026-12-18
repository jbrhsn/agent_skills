# syntax=docker/dockerfile:1
# Same compiler as rust-toolchain.toml. Cache mounts keep the registry and target/ between
# builds; on CI builders without a persistent cache, cargo-chef is the next step up.
FROM rust:__RUST__-slim-trixie AS builder
WORKDIR /app
COPY . .
RUN --mount=type=cache,target=/usr/local/cargo/registry \
    --mount=type=cache,target=/app/target \
    cargo build --release --locked && cp target/release/__NAME__ /usr/local/bin/app

# Distroless: glibc and CA certificates, no shell, runs as uid 65532.
FROM gcr.io/distroless/cc-debian13:nonroot
COPY --from=builder /usr/local/bin/app /app
ENV PORT=8000 LOG_JSON=true
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD ["/app", "healthcheck"]
CMD ["/app"]
