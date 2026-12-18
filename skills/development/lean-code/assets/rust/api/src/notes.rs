//! Example feature, an in-memory note list: rename or replace it with your first real feature.
//! Split it into `notes/routes.rs` and `notes/service.rs` when it outgrows one file.

use std::sync::{PoisonError, RwLock, RwLockReadGuard};

use axum::{
    Json, Router,
    extract::{Path, State},
    http::StatusCode,
    routing::get,
};
use serde::{Deserialize, Serialize};

use crate::{AppState, error::AppError};

/// Note text: trimmed and never empty. Parsed once at the edge (serde calls `try_from`), so the
/// service can trust it; invalid JSON bodies get a 422 from axum before any handler runs.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(try_from = "String")]
pub struct NoteText(String);

impl TryFrom<String> for NoteText {
    type Error = &'static str;

    fn try_from(text: String) -> Result<Self, Self::Error> {
        let text = text.trim();
        if text.is_empty() {
            Err("text must not be empty")
        } else {
            Ok(Self(text.to_owned()))
        }
    }
}

#[derive(Debug, Clone, Serialize)]
pub struct Note {
    pub id: usize,
    pub text: NoteText,
}

#[derive(Debug, Deserialize)]
pub struct NewNote {
    text: NoteText,
}

/// Holds the notes. Swap the `RwLock<Vec>` for a repository when a database arrives.
#[derive(Debug, Default)]
pub struct NoteService {
    notes: RwLock<Vec<Note>>,
}

impl NoteService {
    pub fn list(&self) -> Vec<Note> {
        self.read().clone()
    }

    pub fn get(&self, id: usize) -> Option<Note> {
        self.read().iter().find(|note| note.id == id).cloned()
    }

    pub fn add(&self, text: NoteText) -> Note {
        let mut notes = self.notes.write().unwrap_or_else(PoisonError::into_inner);
        let note = Note { id: notes.len() + 1, text };
        notes.push(note.clone());
        note
    }

    // A panic elsewhere can't leave a `Vec` half-written, so a poisoned lock is still safe to use.
    fn read(&self) -> RwLockReadGuard<'_, Vec<Note>> {
        self.notes.read().unwrap_or_else(PoisonError::into_inner)
    }
}

pub fn routes() -> Router<AppState> {
    Router::new()
        .route("/notes", get(list).post(create))
        .route("/notes/{id}", get(fetch))
}

async fn list(State(state): State<AppState>) -> Json<Vec<Note>> {
    Json(state.notes.list())
}

async fn fetch(State(state): State<AppState>, Path(id): Path<usize>) -> Result<Json<Note>, AppError> {
    state.notes.get(id).map(Json).ok_or(AppError::NotFound("note"))
}

async fn create(State(state): State<AppState>, Json(new): Json<NewNote>) -> (StatusCode, Json<Note>) {
    (StatusCode::CREATED, Json(state.notes.add(new.text)))
}

#[cfg(test)]
mod tests {
    use super::NoteText;

    #[test]
    fn note_text_is_trimmed() {
        assert_eq!(NoteText::try_from("  buy milk ".to_owned()).unwrap().0, "buy milk");
    }

    #[test]
    fn blank_note_text_is_rejected() {
        assert!(NoteText::try_from("   ".to_owned()).is_err());
    }
}
