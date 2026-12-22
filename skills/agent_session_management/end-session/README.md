# end-session

<p align="center">
  <img src="../../../assets/readme/hero-end-session.svg" alt="Wrap up without losing the thread: save, rotate, archive, commit" width="100%">
</p>

Saves project memory to `.agent_docs/handoff.md`: a project snapshot, cumulative learnings, the current session, and the two sessions before it. Then it commits the session's changes locally. Pair it with [init-session](../init-session/README.md) to resume.

Use it when wrapping up, when you want a checkpoint, or before a context reset. A checkpoint saves and then keeps working.

<p align="center">
  <img src="../../../assets/readme/diagram-handoff.svg" alt="One handoff keeps a snapshot, learnings, three sessions, and an archive of earlier versions" width="100%">
</p>

- `scripts/handoff_write.py` writes the file, rotates session history, and archives the previous version to `.agent_docs/archive/`. It is stdlib-only and runs with `uv run`; if uv is missing, the agent edits the file directly.
- `references/payload-schema.md` describes the JSON payload, rotation versus `--checkpoint`, and exit codes.
- `assets/handoff_template.md` gives the section layout, for when the file is written by hand.

The commit includes only the session's work: unrelated edits and existing staging are left alone. It never pushes, amends, bypasses hooks, or force-adds an ignored `.agent_docs/`. Whether `.agent_docs/` is committed follows the project's existing ignore rules.
