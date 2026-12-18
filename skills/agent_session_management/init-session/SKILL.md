---
name: init-session
description: Restores project memory and recent session context from .agent_docs/handoff.md. Use when resuming work, recovering after a context reset, or handling a request that assumes prior context the conversation lacks. Not for saving a handoff; use end-session for that.
---

# Init Session

Get back up to speed on the project from `.agent_docs/handoff.md`, then continue the user's task. Loading context is a means, not the task: don't replay the handoff into chat, and don't wait for permission to carry on.

## Outcome

You know the project, the recent decisions, what was verified, and what is still open. You are acting on the user's request, or proposing the next step if the user hasn't made one.

## Read the handoff

`<skill-dir>` is this skill's installed folder.

```bash
uv run <skill-dir>/scripts/handoff_read.py --repo-root <project> --format json
```

It returns the snapshot, the learnings, three sessions (the current one with done, decisions, verification, and open items), any custom sections, and the paths of root instruction files (not their contents). `--open-only` returns just the open items; use it when the full memory is already in context or the user only asks what's next. `--format text` gives a readable version. If uv isn't available, read the file directly.

- **No handoff:** this is normal for a first session. Start from the project and the request.
- **Exit 2 (unreadable):** say so and work from the project itself. Don't invent history.

## Use it well

- **Memory is a claim, not a fact.** It describes the project as it was when written. Before acting on something it says, check the relevant files or the Git status. When they disagree, the current evidence and the user's latest instructions win. Don't ask the user to reconfirm everything.
- **Learnings are the valuable part:** decisions, rejected approaches, and user preferences. Follow them unless the user says otherwise.
- **Instruction files stay in charge of how to work** (AGENTS.md, CLAUDE.md, and similar); the handoff covers project state. Read any that aren't already loaded, but don't reread what is already in context.
- **Open the archive or linked docs only** when the task needs a detail the handoff lacks.

## Then continue

Give a brief recap when it helps: the latest outcome, the open work relevant to the request, and your next action. Then continue the requested work. Ask what to pick up only when the user asked just for a recap or there is no clear next task. A context reset doesn't end the task in progress.
