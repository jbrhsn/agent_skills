---
name: end-session
description: Saves compact project memory, the current session, and two previous sessions to .agent_docs/handoff.md, then commits the session's changes to Git. Use when the user wraps up, asks for a checkpoint or handoff, or context is about to reset. Not for resuming work; use init-session for that.
---

# End Session

Write `.agent_docs/handoff.md` so that a fresh agent with no memory of this conversation can pick up the project and continue correctly. Then commit the session's work. A checkpoint does the same and then carries on with the task; stop only when the user is wrapping up.

## Outcome

- `.agent_docs/handoff.md` is updated with five sections, and the previous version is archived automatically.
- This session's changes are in a local commit, unless the user asked for memory only.
- A short report: the handoff path, the commit hash or why there is none, and any important open work.

## What makes a good handoff

The reader is a capable agent arriving cold. It can read the code, but it cannot read this conversation. So write down what the code doesn't tell it:

- **Decisions and their reasons,** including rejected approaches. Otherwise the next agent proposes them again.
- **The user's preferences and corrections:** anything you were told to do differently.
- **State, with evidence:** what was done, what was verified and how (the exact command and its result), and what is untested, failing, or blocked. An unrun check must never read as passed.
- **Next actions concrete enough to start on:** the file, the function, the first step.
- **Pitfalls that cost time** this session.

Leave out what the code or docs already say (link to them instead), the story of how you got there, and anything secret.

| Weak | Strong |
|---|---|
| Worked on auth. | Moved token refresh into `auth/session.py`; `uv run pytest tests/auth`: 12 passed. Refresh-on-401 in the client is untested. |
| Decided to use Postgres. | Chose Postgres over SQLite because two workers write concurrently. The user agreed; don't revisit. |
| TODO: fix bugs. | Open: `parse_date` drops the timezone on ISO strings ending in `Z`; start at `utils/dates.py:41`. |

## Sections

| Section | Holds |
|---|---|
| Project Snapshot | Purpose, architecture, key paths, how to run and test, links to authoritative docs |
| Cumulative Learnings | Durable decisions with reasons, user preferences, constraints, pitfalls, rejected approaches |
| Previous Session | The session before Last |
| Last Session | The session before this one |
| Current Session | Date, focus, done, decisions, verification, and all open work in the project |

Maintain Cumulative Learnings as a document, not a log: merge duplicates, correct anything that has gone stale, and promote durable facts out of the oldest session before it rotates away. Carry open work forward until it is done or the user drops it, even when it is unrelated to today's task. A handoff of about 1-2k tokens is typical, but important context matters more than the number.

## Sessions and rotation

The handoff keeps the current session plus the two before it. The first save of a new session rotates the history (current becomes last, last becomes previous). Later saves in the same session, such as checkpoints or a save after context compaction, use `--checkpoint` and send the whole current record, not just what changed. A session is a distinct sitting of work, not a calendar date.

## Write it

Read [references/payload-schema.md](references/payload-schema.md), build the payload, and save it as `<project>/.temp/handoff_payload.json`. `<skill-dir>` below is this skill's installed folder. Preview first, then write:

```bash
uv run <skill-dir>/scripts/handoff_write.py --repo-root <project> --input <project>/.temp/handoff_payload.json --dry-run
uv run <skill-dir>/scripts/handoff_write.py --repo-root <project> --input <project>/.temp/handoff_payload.json
```

Check the preview for lost facts or dropped open items before writing. Supplied `learnings` replace the whole section, so merge in the existing ones first.

If uv isn't available, edit the file directly with file tools. Copy the old file into `.agent_docs/archive/` first, and keep the headings from [assets/handoff_template.md](assets/handoff_template.md).

## Commit

Commit only this session's work. Review the status and the diff, stage the files or hunks that belong to the session, and leave unrelated edits and existing staging alone. Ask only if you genuinely can't tell what belongs. Write the message about the outcome, and mark incomplete work as a checkpoint.

- Include `.agent_docs/` only if the project already tracks it. Never force-add it or change ignore rules.
- Don't push, amend, bypass hooks, or change the Git identity unless asked. If something blocks the commit, keep the handoff and report the blocker.
- If there is nothing to commit, or the project isn't a Git repository, skip the commit and say so.
- Don't rewrite the handoff just to record the commit hash; that would leave a new uncommitted change.
