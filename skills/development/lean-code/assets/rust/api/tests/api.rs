//! HTTP tests: requests go straight into the router with `oneshot`, so no server and no port.

use __PKG__::{AppState, app};
use axum::{
    Router,
    body::{Body, to_bytes},
    http::{Request, StatusCode, header},
};
use serde_json::{Value, json};
use tower::ServiceExt;

async fn send(router: &Router, request: Request<Body>) -> (StatusCode, Value) {
    let response = router.clone().oneshot(request).await.expect("router never fails");
    let status = response.status();
    let body = to_bytes(response.into_body(), usize::MAX).await.expect("readable body");
    (status, serde_json::from_slice(&body).unwrap_or(Value::Null))
}

fn get(uri: &str) -> Request<Body> {
    Request::get(uri).body(Body::empty()).expect("valid request")
}

fn post_json(uri: &str, body: &Value) -> Request<Body> {
    Request::post(uri)
        .header(header::CONTENT_TYPE, "application/json")
        .body(Body::from(body.to_string()))
        .expect("valid request")
}

#[tokio::test]
async fn health_returns_ok() {
    let (status, _) = send(&app(AppState::default()), get("/health")).await;
    assert_eq!(status, StatusCode::OK);
}

#[tokio::test]
async fn created_note_can_be_fetched() {
    let router = app(AppState::default());

    let (status, created) = send(&router, post_json("/notes", &json!({ "text": " buy milk " }))).await;
    assert_eq!(status, StatusCode::CREATED);
    assert_eq!(created, json!({ "id": 1, "text": "buy milk" }));

    let (status, fetched) = send(&router, get("/notes/1")).await;
    assert_eq!(status, StatusCode::OK);
    assert_eq!(fetched, created);
}

#[tokio::test]
async fn blank_note_is_rejected() {
    let (status, _) = send(&app(AppState::default()), post_json("/notes", &json!({ "text": "  " }))).await;
    assert_eq!(status, StatusCode::UNPROCESSABLE_ENTITY);
}

#[tokio::test]
async fn missing_note_returns_404() {
    let (status, body) = send(&app(AppState::default()), get("/notes/42")).await;
    assert_eq!(status, StatusCode::NOT_FOUND);
    assert_eq!(body, json!({ "error": "note not found" }));
}
