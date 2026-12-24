# AGENTS.md

Always loaded, so it holds only what applies on every turn. Details live in `scripts/README.md` (sync), `agents/README.md` (agents), and `plugins/README.md` (plugins).

## What this repo is

A curated collection of skills, agents, and one plugin for coding agents. Every skill aims to let small, cheap models (Haiku, small Gemini models) produce above-average work. Skills are written with a stronger model and the maintainer so their reasoning and opinions reach the executor. The maintainer tests skills in real use and revises them from feedback. The repo holds no evaluation suites or test scripts.

- `skills/{category}/{name}/`: 8 skills, each with a `SKILL.md`, a `README.md`, and optional `references/`, `scripts/`, and `assets/`.
- `agents/`: `orchestrator.md` and `executor.md` in `orchestrator_mode_agents/`, `ask.md` in `ask_mode_agents/`, and a hand-written `ANTIGRAVITY_AGENTS.md`.
- `plugins/search-internet/`: OpenCode only, opt-in.
- `assets/readme/`: SVG banners, cards, and diagrams for the READMEs, never synced. Their text repeats README facts, so update both together.
- `scripts/`: sync tooling. Run `sync_all.py` for everything, or a per-platform script.

## Rules

- When writing or revising a skill, read [WRITING_GUIDE.md](WRITING_GUIDE.md). Its hard constraints are fixed and the rest are defaults. Prefer adding reasoning, opinions, and examples over adding rules.
- Edit canonical sources here, never the synced copies in user config folders. Read a skill's `SKILL.md`, `README.md`, and its resources before changing it.
- Refer to skills by name, never by path, in anything that gets synced. Sync flattens category folders.
- No secrets in skills, agents, or scripts. Check any new script or `allowed-tools` entry for side effects its description doesn't imply.
- Run Python with `uv run`, using the project's `.venv`. Save one-off programs under `.temp/` (gitignored) and run the saved file.
- Keep Markdown unwrapped: one line per paragraph or list item. Leave frontmatter, tables, and code fences as they are. Put a blank line between lines that must render separately.
- Your work here is to read, edit, and sync. Never test a skill: don't run its workflow, its scripts, or its setup, and don't install what it needs, not even in a temporary folder. The user tests skills in real use and brings back feedback. Rereading your edits, checking links and syntax without running anything, and the sync commands below are fine. In your report, say what is untested.
- Don't add evaluation suites, fixtures, or test scripts. Scripts a skill runs while in use belong in its own `scripts/`.

## Sync

```bash
uv run scripts/sync_all.py --dry-run   # preview; run after any sync-affecting change
uv run scripts/sync_all.py --verify    # sync and check SHA-256 parity
```

Single-platform flags: `--opencode-only`, `--claude-only`, `--codex-only`, `--bob-only`, `--antigravity-only`. To sync named skills only: `--skills a,b`.

| Platform | Gets |
|---|---|
| OpenCode | Skills, all 3 agents composed with plugin overlays, and plugins |
| Claude Code | Skills, plus `executor` translated into a subagent |
| Antigravity | Skills, plus `ANTIGRAVITY_AGENTS.md` copied to `~/.gemini/config/AGENTS.md` |
| IBM Bob, Codex/ChatGPT | Skills only |

## Safety

- `~/.claude/` and `~/.gemini/config/` hold settings and history. Never wipe them. Pruning is limited to the folders listed in each destination's manifest, so keep it that way and don't replace it with a directory wipe.
- Destinations also hold skills this repo doesn't manage. Leave them alone.
- An OpenCode plugin's tool is available to every agent unless an overlay denies it, so the plugin's runtime file and its overlays must install together. `--plugins` handles both, and omitting it uninstalls plugins.
- Each destination follows its platform's documented location and format, recorded with sources under "Platform standards" in `scripts/README.md`. Check that table before changing a path, and update it when a platform changes.
