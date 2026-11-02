# end-session

Maintains project memory plus the current session and two previous sessions in `.agent_docs/handoff.md`, then creates a local Git commit for session changes. Pair with [init-session](../init-session/README.md) to resume. Use for wrapping up, checkpoints, and context resets; checkpoints do not stop ongoing work.

See [SKILL.md](SKILL.md) for memory selection and Python execution guidance. Python commands use `uv run` with the target project's `.venv`; generated payloads and scripts belong under the project `.temp/`. If uv is absent, the agent asks for installation confirmation before installing it; file tools remain available while installation is pending or declined.

## Helper contract

Resolve the script from the installed skill directory. Run from any project subdirectory or specify `--repo-root`:

```bash
uv run --python /absolute/project/.venv/bin/python python /absolute/path/to/end-session/scripts/handoff_write.py --repo-root /absolute/project --input /absolute/project/.temp/handoff_payload.json --dry-run
uv run --python /absolute/project/.venv/bin/python python /absolute/path/to/end-session/scripts/handoff_write.py --repo-root /absolute/project --input /absolute/project/.temp/handoff_payload.json
```

The stdlib-only helper requires Python 3.8+ via uv. The payload schema, rotation and `--checkpoint` rules, archive behavior, and exit codes are in [references/payload-schema.md](references/payload-schema.md), which the agent reads when writing a handoff.

On the first save for a project, the agent starts from `assets/handoff_template.md`, which defines the five-section layout the helper expects.

Read archives only for relevant older evidence. Keep the main file compact by deduplicating and correcting durable facts, retaining actionable project state, and linking detailed references. Choose whether to commit `.agent_docs/` according to project conventions; this skill does not change ignore rules.

## Git commit

The agent commits the session's relevant changes after saving memory; the Python helper does not execute Git. This also applies to checkpoints unless the user asks for a memory-only save or no commit. The agent reviews the commit scope, preserves unrelated edits and staging, follows project checks and commit-message conventions, and reports the resulting hash. Incomplete work can be recorded as a checkpoint with outstanding validation clearly documented.

Ignored memory stays local while eligible project changes are committed. A clean tree produces no empty commit, and a non-Git project receives only the saved memory. Commit blockers are reported without bypassing hooks or changing identity. Pushing and amending require a separate request. See [SKILL.md](SKILL.md) for the complete workflow.
