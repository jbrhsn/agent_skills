---
name: init-session
description: Restores project memory and recent session context from .agent_docs/handoff.md. Use when resuming work, recovering after a context reset, or handling a request that assumes prior context the conversation lacks. Not for saving a handoff; use end-session for that.
---

# Init Session

Restore enough context to act on the user's request. The handoff contains project-wide memory, current work, and two earlier sessions; load it once rather than rediscovering the project or replaying it into chat.

## Python execution

Run the helper with `uv run` through the target project's `.venv`, as in the command below. Save any new reusable script under `/absolute/project/.temp/` and run that file; do not pass program source through the terminal. If `uv --version` fails, say this workflow needs uv and ask before installing it (an earlier explicit approval counts). If installation is declined or unavailable, read the handoff with file tools and continue independent work rather than falling back to bare Python.

## Restore context

Resolve the helper from this skill's installed directory and pass the target project explicitly:

```bash
uv run --python /absolute/project/.venv/bin/python python /absolute/path/to/init-session/scripts/handoff_read.py --repo-root /absolute/project --format json
```

Read the project snapshot and cumulative learnings as durable memory, then the current session and two preceding sessions for concrete context. The helper returns done work, decisions, verification, and open items as well as historical summaries. Read referenced documents or archived snapshots only when the task needs details absent from the handoff. Avoid loading the archive wholesale.

Use `--open-only` for a request that only asks for the next tasks, or when full project memory is already in context. It is not a substitute for restoring missing context before implementation. A missing handoff is a normal first-session state; begin from the current project and request. A read error is different: report it and use accessible project evidence without inventing history.

The helper reports root rule files without printing their contents. Follow the host's instruction discovery rules, including applicable parent and nested instructions. Read applicable files not already loaded; do not reread known content just because a session started. Keep instruction files authoritative for working rules and use the handoff for project state.

Treat remembered state as historical evidence. Before acting, check the relevant files or status; reconcile contradictions with current evidence and the user's latest instructions. Do not require the user to reconfirm everything recorded in memory.

Give a brief recap if useful: latest outcome, relevant open work, and the next action. Continue work already requested or authorized. Ask what to pick up only when the user asked solely for a recap or there is no clear next task. A context reset does not end or replace the active objective.
