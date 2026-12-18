# Agent Session Skills

Two paired skills keep compact project memory across agent sessions and context resets, in `.agent_docs/handoff.md`.

| Skill | Purpose |
|---|---|
| [init-session](init-session/README.md) | Restore project memory and recent sessions, verify them against the current files, and continue the task |
| [end-session](end-session/README.md) | Save project memory, the current session, and two previous sessions, then commit the session's work locally |

The handoff is an index and decision record, not a transcript: it holds what the code doesn't say, such as decisions and their reasons, user preferences, verified versus untested state, and concrete next steps. Older versions are archived in `.agent_docs/archive/`. The helpers are stdlib-only Python run with `uv run`; without uv, the agent reads and writes the file directly. Neither skill changes ignore rules, so whether `.agent_docs/` is committed is up to the project.
