# Synthetic task: bounded feature

## User request

Plan a clear-search button for our orders table. Write one concise Markdown plan under `docs/features/clear-search.md`. Do not implement anything or create a separate PRD.

## Supplied project evidence

The table has a search query, a selected sort, and a current page stored in URL state. Clearing search must empty only the query, preserve the selected sort, and reset the page to one. The control must be keyboard accessible, retain focus after use, and be disabled when the query is empty. Existing notes live under `docs/features/`.

This fixture supplies behavior but no application source, test runner, or fixtures. Do not invent existing paths or runnable commands. Proposed implementation entry points may be labeled as proposals. No unanswered product question requires an interview; implementation readiness still requires source and environment evidence.
