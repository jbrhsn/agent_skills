//! HTTP API. `app` builds the router; `main.rs` only runs it, so tests call `app` directly.

pub mod config;
pub mod error;
pub mod notes;

use std::sync::Arc;

use axum::{Router, routing::get};
use tower_http::trace::TraceLayer;

use crate::notes::NoteService;

/// Everything handlers need, built once at startup and shared. Tests build it with fakes.
#[derive(Clone, Default)]
pub struct AppState {
    pub notes: Arc<NoteService>,
}

pub fn app(state: AppState) -> Router {
    Router::new()
        .route("/health", get(health))
        .merge(notes::routes())
        .layer(TraceLayer::new_for_http())
        .with_state(state)
}

async fn health() -> &'static str {
    "ok"
}
