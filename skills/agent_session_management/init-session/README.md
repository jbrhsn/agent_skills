# init-session

<p align="center">
  <img src="../../../assets/readme/hero-init-session.svg" alt="Back up to speed, then keep going: snapshot, learnings, last session and open items" width="100%">
</p>

Restores project memory from `.agent_docs/handoff.md`: the snapshot, the learnings, the latest session, and the two before it. The agent then continues the user's task. Pair it with [end-session](../end-session/README.md).

Use it when resuming a project, after a context reset, or when a request assumes context the conversation doesn't have.

`scripts/handoff_read.py` is stdlib-only and runs with `uv run`:

```bash
uv run <skill-dir>/scripts/handoff_read.py --repo-root <project> --format json   # or --format text
uv run <skill-dir>/scripts/handoff_read.py --repo-root <project> --open-only     # open items only
```

Without `--repo-root`, it walks up from the current directory looking for `.git` or `.agent_docs`. A missing handoff exits 0, because that is a normal first session, and an unreadable one exits 2. It lists root instruction files and their approximate token cost without printing their contents. It counts archives but doesn't load them.

The agent treats the remembered state as something to verify against the current files, not as ground truth.
