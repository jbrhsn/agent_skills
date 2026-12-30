# AGENTS.md

Always loaded, so it holds only what applies on every turn. Details live in `scripts/README.md` (sync), `agents/README.md` (agents), and `plugins/README.md` (plugins).

## What this repo is

A curated collection of skills, agents, and one plugin for coding agents. **The goal: a lower-end model using a skill gets a very good outcome, comparable to a highly capable model's, at less cost.** Skills are written with a highly capable model and the maintainer so their reasoning and opinions reach the executor. The maintainer tests skills in real use and revises them from feedback. The repo holds no evaluation suites or test scripts.

- `skills/{category}/{name}/`: 9 skills, each with a `SKILL.md`, a `README.md`, and optional `flows/`, `references/`, `scripts/`, and `assets/`.
- `agents/`: `orchestrator.md` and `executor.md` in `orchestrator_mode_agents/`, `ask.md` in `ask_mode_agents/`, and a hand-written `ANTIGRAVITY_AGENTS.md`.
- `plugins/search-internet/`: OpenCode only, opt-in.
- `assets/readme/`: SVG banners, cards, and diagrams for the READMEs, never synced. Their text repeats README facts, so update both together.
- `scripts/`: sync tooling. Run `sync_all.py` for everything, or a per-platform script.

## Rules

- When writing or revising a skill, read [WRITING_GUIDE.md](WRITING_GUIDE.md). Its hard constraints are fixed and the rest are defaults. Prefer adding reasoning, opinions, and examples over adding rules.
- Edit canonical sources here, never the synced copies in user config folders. Read a skill's `SKILL.md`, `README.md`, and its resources before changing it.
- **Every skill stands alone and complements the others.** It finishes its own job with no other skill installed. Where a step needs work outside its scope, it tells the agent to check for an available skill that does that work, described by what it does and never by a skill's name, and says what to do if there is none. Example: a film needs painted scenery, so the video skill says to look for a skill that makes such pictures, and otherwise to draw simple SVG or use free media. "Standing alone, working together" in [WRITING_GUIDE.md](WRITING_GUIDE.md) shows how to write it.
- **One owner per area.** Still pictures of every kind belong to `image-studio`, video and sound to `video-studio`, written posts and articles to `content-crafter`. When a new skill takes over an area, remove that area from the other skills in the same change. What a skill can't work without may stay in it, such as the simple drawings inside a film.
- Names of other skills belong only in the READMEs, and in `init-session` and `end-session`, which share one file. Never refer to a skill by path in what the agent reads: sync flattens category folders.
- **Name no specific AI model for running a skill or agent.** The skills run on many platforms, so speak of a highly capable, an average, or a lower-end model. Models a skill itself downloads or writes prompts for, such as speech models or image generators, keep their names.
- **A skill's README describes, it doesn't claim.** What the skill is about, how to use it, how it works. No results, scores, evaluations or promises.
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

By default the four primary platforms sync: OpenCode, Claude Code, Codex, and Antigravity. Cursor and Cline are opt-in. `--platforms claude,cursor` syncs exactly the platforms named, `--platforms all` syncs all six, and `--<platform>-only` (such as `--claude-only`) is shorthand for one. To sync named skills: `--skills a,b`. To leave agents and plugins alone: `--only skills` (or `--only agents` to leave skills alone).

| Platform | Gets |
|---|---|
| OpenCode | Skills, all 3 agents composed with plugin overlays, and plugins |
| Claude Code | Skills, plus `executor` translated into a subagent |
| Antigravity | Skills, plus `ANTIGRAVITY_AGENTS.md` copied to `~/.gemini/config/AGENTS.md` |
| Codex/ChatGPT | Skills only |
| Cursor, Cline (opt-in) | Skills only |

## Safety

- `~/.claude/` and `~/.gemini/config/` hold settings and history. Never wipe them. Pruning is limited to the folders listed in each destination's manifest, so keep it that way and don't replace it with a directory wipe.
- Destinations also hold skills this repo doesn't manage. Leave them alone.
- An OpenCode plugin's tool is available to every agent unless an overlay denies it, so the plugin's runtime file and its overlays must install together. `--plugins` handles both, and omitting it uninstalls plugins.
- Each destination follows its platform's documented location and format, recorded with sources under "Platform standards" in `scripts/README.md`. Check that table before changing a path, and update it when a platform changes.
