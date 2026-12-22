# Agent Session Skills

<p align="center">
  <img src="../../assets/readme/hero-session.svg" alt="Memory that survives a reset: init-session picks up, end-session puts down" width="100%">
</p>

Two paired skills keep compact project memory across agent sessions and context resets, in `.agent_docs/handoff.md`.

<p align="center">
  <a href="init-session/README.md"><img src="../../assets/readme/card-init-session.svg" alt="init-session: Restores project memory, checks it against the current files, and continues your task." width="49%"></a>
  <a href="end-session/README.md"><img src="../../assets/readme/card-end-session.svg" alt="end-session: Saves a compact handoff, archives the older version, and commits the session's work locally." width="49%"></a>
</p>

<p align="center">
  <img src="../../assets/readme/diagram-session.svg" alt="The session loop: init-session, work, end-session, handoff.md, and back to the start" width="100%">
</p>

| Skill | Purpose |
|---|---|
| [init-session](init-session/README.md) | Restore project memory and recent sessions, verify them against the current files, and continue the task |
| [end-session](end-session/README.md) | Save project memory, the current session, and two previous sessions, then commit the session's work locally |

The handoff is an index and decision record, not a transcript: it holds what the code doesn't say, such as decisions and their reasons, user preferences, verified versus untested state, and concrete next steps. Older versions are archived in `.agent_docs/archive/`. The helpers are stdlib-only Python run with `uv run`; without uv, the agent reads and writes the file directly. Neither skill changes ignore rules, so whether `.agent_docs/` is committed is up to the project.
