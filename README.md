<div align="center">

# Agent Skills 

<img src="./assets/readme/hero-root.svg" alt="Expert judgment for every agent: skills, agents and plugins that carry a stronger model's reasoning to the small one doing the work" width="100%">

**Skills, agents, and plugins for AI coding agents.**

For OpenCode, Claude Code, Codex/ChatGPT, and Google Antigravity, with Cursor and Cline as opt-in targets. One repo is the source of truth; sync scripts push it to each platform.

**The goal:** help lower-end models reach outcomes comparable to those of highly capable models, at less cost.

**9 skills** · **3 base agents** · **1 opt-in plugin**

[![License: MIT](https://img.shields.io/badge/License-MIT-6D45EE.svg)](./LICENSE)

[Skills](#skills) · [Agents](#agents) · [Plugins](#plugins) · [External dependencies](#external-dependencies) · [Getting started](#getting-started) · [Layout](#layout)

</div>

---

## What's here

| Layer | What it is | Where it syncs |
|---|---|---|
| **Skills** | Prompt playbooks the agent loads on demand ([`skills/`](./skills/)) | All four primary platforms; Cursor and Cline opt-in |
| **Agents** | Per-mode agent definitions with permission models ([`agents/`](./agents/)) | OpenCode, Claude Code, Antigravity |
| **Plugins** | Runtime tools bundled with the agent overlays that govern them ([`plugins/`](./plugins/)) | OpenCode only, opt-in |

---

## Skills

Click a card to open its guide.

### [Session Management](./skills/agent_session_management/)

Load and save project context across agent sessions.

<p align="center">
  <a href="./skills/agent_session_management/init-session/README.md"><img src="./assets/readme/card-init-session.svg" alt="init-session: Restores project memory, checks it against the current files, and continues your task." width="49%"></a>
  <a href="./skills/agent_session_management/end-session/README.md"><img src="./assets/readme/card-end-session.svg" alt="end-session: Saves a compact handoff, archives the older version, and commits the session's work locally." width="49%"></a>
</p>

### [Learning](./skills/learning/)

Plan a learning path or repository, then turn its briefs into illustrated lessons, chapter by chapter.

<p align="center">
  <a href="./skills/learning/create-learning-repo/README.md"><img src="./assets/readme/card-create-learning-repo.svg" alt="create-learning-repo: Turns a goal into a roadmap or a repository with chapter briefs, first tasks and progress tracking." width="49%"></a>
  <a href="./skills/learning/author-chapter/README.md"><img src="./assets/readme/card-author-chapter.svg" alt="author-chapter: Writes lessons told as a story, with examples, practice and pictures it draws itself." width="49%"></a>
</p>

### [Development](./skills/development/)

Plan a build as spec-driven docs, then write the code lean. lean-code covers Python (uv, FastAPI), TypeScript/Node (pnpm, Hono), React (Vite or Next.js), Solidity (Foundry), and Rust (Cargo, axum, clap).

<p align="center">
  <a href="./skills/development/spec-plan/README.md"><img src="./assets/readme/card-spec-plan.svg" alt="spec-plan: Turns an idea into a PRD, styled mockups, a technical spec and a phased, UI-first plan." width="49%"></a>
  <a href="./skills/development/lean-code/README.md"><img src="./assets/readme/card-lean-code.svg" alt="lean-code: Writes, simplifies, scaffolds and reviews code. The smallest correct diff wins." width="49%"></a>
</p>

### [Content Creation](./skills/content_creation/)

Each skill owns one area. content-crafter writes: a LinkedIn post, a Medium article, or X posts from your draft, plus virality reviews and idea mining. image-studio makes every still picture, from logos, thumbnails and carousels to diagrams and edited photos. video-studio makes films: topic, script, voice, storyboard, film, Shorts, titles and description.

<p align="center">
  <a href="./skills/content_creation/content-crafter/README.md"><img src="./assets/readme/card-content-crafter.svg" alt="content-crafter: Adapts your draft for LinkedIn, Medium or X, in your own voice." width="49%"></a>
  <a href="./skills/content_creation/image-studio/README.md"><img src="./assets/readme/card-image-studio.svg" alt="image-studio: Makes and edits still pictures: logos, thumbnails, carousels, diagrams, photos and more." width="49%"></a>
  <a href="./skills/content_creation/video-studio/README.md"><img src="./assets/readme/card-video-studio.svg" alt="video-studio: Makes videos on your computer, from idea and script to film, Shorts and upload text." width="49%"></a>
</p>

Every skill works alone. When a job needs something outside its area, the skill tells the agent to look for an installed skill that does it, and what to do if there is none, so the skills add up without depending on each other.

---

## Agents

Three base definitions in [`agents/`](./agents/), built around a safety split: the planner holds no edit or bash power, the implementer does and gates destructive commands.

<p align="center">
  <img src="./assets/readme/diagram-agents.svg" alt="A request goes to the orchestrator, which sends units to parallel executors; each builds, verifies and returns a short summary" width="100%">
</p>

| Agent | Mode | Role |
|---|---|---|
| **orchestrator** | `primary` | Decomposes a request, delegates every unit of work to executors (≤4 in parallel). Never edits, never runs bash |
| **executor** | `subagent` | Implements *and verifies* one unit end-to-end. Edit + bash, with `rm -rf`, `git push`, `sudo` and friends behind `ask` |
| **ask** | `primary` | Read-only conversational exploration. No edit, bash, or delegation |

Only `executor` translates to a Claude Code subagent (`~/.claude/agents/`) — Claude Code's own top-level session is the primary-agent equivalent. For Antigravity, [`agents/ANTIGRAVITY_AGENTS.md`](./agents/ANTIGRAVITY_AGENTS.md) carries the equivalent standing rules into its global instructions file. See [`agents/README.md`](./agents/README.md).

## Plugins

Optional, OpenCode-only, opt-in per sync. A plugin ships a runtime tool **plus** the agent overlays that constrain it — installed together, since a plugin tool is otherwise allowed in every agent by default.

| Plugin | What it adds |
|---|---|
| [`search-internet`](./plugins/search-internet/) | `web_search_tool` (Tavily → Firecrawl → self-hosted fallback) and a `researcher` subagent that keeps raw results out of the orchestrator's context |

Base agents are never edited by a plugin — overlays are merged in memory at sync time. See [`plugins/README.md`](./plugins/README.md).

---

## External dependencies

Syncing installs only the skill files. Some skills download tools or models later, when you first use them in a project:

| Skill | What it downloads | Where it goes | In Git |
|---|---|---|---|
| [`video-studio`](./skills/content_creation/video-studio/README.md#external-dependencies) | `uv`, Python, `ffmpeg`, Node, headless Chrome, fonts; speech, voice and picture models. 0.2 GB to about 8 GB, depending on the flow | `assets/tools/`, `assets/models/` | ignored |
| [`image-studio`](./skills/content_creation/image-studio/README.md#external-dependencies) | `uv`, Python, headless Chrome, fonts; models for cut-outs, faces and speech. Nothing to about 2.3 GB, depending on the flow | `assets/tools/`, `assets/models/` | ignored |
| [`lean-code`](./skills/development/lean-code/README.md#external-dependencies) | The packages of a project it scaffolds or checks | The project's own `.venv/`, `node_modules/`, `target/` or `contracts/lib/` | ignored, except `contracts/lib/` (submodule references) |
| [`create-learning-repo`](./skills/learning/create-learning-repo/README.md#external-dependencies) | Nothing for a JSON plan; PyYAML for a YAML plan | `assets/tools/cache/` | ignored |
| [`author-chapter`](./skills/learning/author-chapter/README.md#external-dependencies) | Headless Chrome, about 100 MB, only if no Chrome, Edge, Chromium or Brave is installed | `assets/tools/chrome/` | ignored |
| `content-crafter`, `spec-plan`, `init-session`, `end-session` | Nothing | | |

How it works:

- **In your project, not on your system.** The `assets/` paths are at the root of the repo you are working in, not in this repo or the skill's folder. Each project gets its own copy, and skills in the same project share it.
- **Only what is needed.** The two studio skills and author-chapter check first, tell you the size, and install only what the job needs.
- **Kept out of Git.** Every download folder gets its own `.gitignore` that ignores everything in it, so your project's main `.gitignore` stays as it is.
- **Easy to remove.** Delete `assets/tools/` and `assets/models/`; they are fetched again when a skill needs them.

Skills with helper scripts run them through [`uv`](https://docs.astral.sh/uv/), which you install yourself; the studio skills bring their own. `uv` may fetch a Python version if you have none that fits. The [`search-internet`](./plugins/search-internet/) plugin downloads nothing, but sends searches to the service you set up.

---

## Getting started

<p align="center">
  <img src="./assets/readme/diagram-sync.svg" alt="skills, agents and plugins flow through sync_all.py to OpenCode, Claude Code, Antigravity and Codex/ChatGPT, and on request to Cursor and Cline" width="100%">
</p>

Requires [`uv`](https://docs.astral.sh/uv/) — the scripts carry PEP 723 headers and resolve their own dependencies. A bare `python3` invocation fails on `ModuleNotFoundError: yaml`.

```bash
uv run scripts/sync_all.py                     # everything, to the four primary platforms
uv run scripts/sync_all.py --dry-run           # preview: new, changed and unchanged skills, writes nothing
uv run scripts/sync_all.py --opencode-only     # one platform
uv run scripts/sync_all.py --platforms cursor,cline   # only the platforms you name; Cursor and Cline are opt-in
uv run scripts/sync_all.py --platforms all     # all six platforms
uv run scripts/sync_all.py --only skills       # skills only; agents and plugins stay as installed

uv run scripts/sync_all.py --list-plugins                       # what's available
uv run scripts/sync_all.py --plugins search-internet --verify   # install a plugin + assert resolved config
uv run scripts/sync_all.py                                      # omit --plugins = uninstall, files pruned
```

### Destinations

| What | Destination | Env override |
|---|---|---|
| OpenCode skills | `~/.config/opencode/skills/` | `OPENCODE_SKILLS` |
| OpenCode agents | `~/.config/opencode/agents/` | `OPENCODE_AGENTS` |
| OpenCode plugins | `~/.config/opencode/plugins/` | `OPENCODE_PLUGINS` |
| Claude Code skills | `~/.claude/skills/` | `CLAUDE_SKILLS` |
| Claude Code agents | `~/.claude/agents/` | `CLAUDE_AGENTS` |
| Codex / ChatGPT skills | `~/.agents/skills/` | `CODEX_SKILLS` |
| Antigravity skills | `~/.gemini/config/skills/` | `ANTIGRAVITY_SKILLS` |
| Antigravity agent rules | `~/.gemini/config/AGENTS.md` | `ANTIGRAVITY_AGENTS` |
| Cursor skills (opt-in) | `~/.cursor/skills/` | `CURSOR_SKILLS` |
| Cline skills (opt-in) | `~/.cline/skills/` | `CLINE_SKILLS` |

```bash
OPENCODE_SKILLS=/custom/path uv run scripts/sync_opencode_skills.py
```

Codex, Cursor, and Cline get skills only. Per-script details: [`scripts/README.md`](./scripts/README.md).

> These are **shared** config directories, not ours alone. Syncing only ever replaces individual skill folders, skips those that did not change, and leaves a same-named skill it did not install alone unless you pass `--adopt`. Agent/plugin pruning is scoped to a `.agent_skills_manifest.json` recording what this tooling wrote. `~/.gemini/config/AGENTS.md` is the one full-overwrite exception — edit it in this repo, not in place.

### Install manually

Any skill folder works as-is in any of the six platforms — same `SKILL.md` layout everywhere.

```bash
cp -r skills/learning/author-chapter ~/.config/opencode/skills/   # or ~/.claude/skills/,
                                                                 # ~/.agents/skills/,
                                                                 # ~/.gemini/config/skills/,
                                                                 # ~/.cursor/skills/, ~/.cline/skills/
cp -r skills/learning/author-chapter .opencode/skills/            # per-project (OpenCode)
```

Agents are one level deeper, under `agents/orchestrator_mode_agents/` and `agents/ask_mode_agents/`:

```bash
cp agents/orchestrator_mode_agents/orchestrator.md \
   agents/orchestrator_mode_agents/executor.md \
   agents/ask_mode_agents/ask.md \
   ~/.config/opencode/agents/
```

### Other harnesses

Skills load natively on OpenCode, Claude Code, Codex/ChatGPT, Antigravity, Cursor, and Cline. Elsewhere:

| Platform | How to load a skill |
|---|---|
| **GitHub Copilot** | Append to `.github/copilot-instructions.md` |
| **ChatGPT / Claude (web)** | Paste `SKILL.md` as your opening message |

The workflow phases and constraints are platform-agnostic — only the loading mechanism differs.

---

## Layout

```
skills/{category}/{skill-name}/
├── SKILL.md        ← agent-facing prompt, YAML frontmatter + body
├── README.md       ← human guide: triggers, workflow, limitations
├── flows/          ← optional: one guide per job, for skills that cover several
├── references/     ← optional: guides, checklists, rubrics the skill loads on demand
├── assets/         ← optional: templates the skill writes from
└── scripts/        ← optional: programs the skill runs
```

Banners and diagrams used by the READMEs live in [`assets/readme/`](./assets/readme/), outside the skill folders so they never sync.

Helper scripts shipped inside skills run on **standard-library Python 3** (3.9+; the Development skills need 3.11+) through `uv run` — no packages to install. The exceptions are listed under [External dependencies](#external-dependencies).

---

## License

MIT — see [LICENSE](./LICENSE).

---

<div align="center">

Made by [jbrhsn](https://github.com/jbrhsn)

</div>
