# Sync Scripts

<p align="center">
  <img src="../assets/readme/hero-scripts.svg" alt="Edit once, install everywhere: one command syncs to four platforms, plus Cursor and Cline on request" width="100%">
</p>

Automated scripts to sync skills, agents, and plugins from this repository to global OpenCode, Antigravity, Claude Code, and Codex/ChatGPT configurations, and on request to Cursor and Cline.

**Jump to:** [Scripts](#scripts) · [Platform standards](#platform-standards) · [What gets synced](#what-gets-synced) · [Typical workflow](#typical-workflow) · [Troubleshooting](#troubleshooting) · [Maintenance](#maintenance)

<p align="center">
  <img src="../assets/readme/diagram-sync.svg" alt="skills, agents and plugins flow through sync_all.py to OpenCode, Claude Code, Antigravity and Codex/ChatGPT, and on request to Cursor and Cline" width="100%">
</p>

## Scripts

### `sync_all.py` (Recommended)
Syncs everything to the four primary platforms in one command, running the per-platform scripts in order. Cursor and Cline are opt-in:

| Target | Scripts run | By default |
|---|---|---|
| `opencode` | `sync_opencode_skills.py`, `sync_opencode_plugins.py`, `sync_opencode_agents.py` | yes |
| `antigravity` | `sync_antigravity_skills.py`, `sync_antigravity_agents.py` | yes |
| `claude` | `sync_claude_skills.py`, `sync_claude_agents.py` | yes |
| `codex` | `sync_codex_skills.py` | yes |
| `cursor` | `sync_cursor_skills.py` | opt-in |
| `cline` | `sync_cline_skills.py` | opt-in |

Plugins run before agents on the OpenCode side: `--verify` inspects resolved tools, which needs the runtime already installed.

With no platform flag, the four primary targets sync. `--platforms a,b` syncs exactly the targets you name, `--platforms all` syncs all six, and each `--*-only` flag is shorthand for one; these can't be combined with each other.

Run everything with **`uv run`** — the scripts carry PEP 723 headers declaring `pyyaml`.

**Usage:**
```bash
uv run scripts/sync_all.py                     # Sync to the four primary targets
uv run scripts/sync_all.py --dry-run           # Preview before syncing
uv run scripts/sync_all.py --opencode-only     # Skills + agents + plugins
uv run scripts/sync_all.py --claude-only       # Skills + the executor subagent
uv run scripts/sync_all.py --antigravity-only  # Skills + AGENTS.md
uv run scripts/sync_all.py --codex-only        # Skills
uv run scripts/sync_all.py --cursor-only       # Skills (opt-in platform)
uv run scripts/sync_all.py --cline-only        # Skills (opt-in platform)

# Several platforms, or one kind of content
uv run scripts/sync_all.py --platforms claude,codex                              # two platforms
uv run scripts/sync_all.py --platforms all                                       # all six platforms
uv run scripts/sync_all.py --only skills                                         # all skills, no agents or plugins
uv run scripts/sync_all.py --only agents                                         # agents (and plugins), no skills
uv run scripts/sync_all.py --only skills --skills lean-code --platforms claude,codex

# Selective skill sync — push only named skills, to all or selected platforms
uv run scripts/sync_all.py --skills author-chapter                               # one skill → primary platforms
uv run scripts/sync_all.py --skills author-chapter,create-learning-repo          # two skills → primary platforms
uv run scripts/sync_all.py --skills author-chapter --antigravity-only            # one skill → one platform
uv run scripts/sync_all.py --skills author-chapter --dry-run                     # preview filter

uv run scripts/sync_all.py --list-plugins                     # List available plugins
uv run scripts/sync_all.py --plugins search-internet --verify # Install a plugin, then verify
uv run scripts/sync_all.py                                    # Omit --plugins to uninstall
```

**Content flag:**
- `--only skills|agents` — `skills` leaves agents and plugins exactly as installed. `agents` syncs agents and OpenCode plugins, which stay together so a plugin is never installed without its overlays; as always, omitting `--plugins` uninstalls them.

**Plugin flags:**
- `--plugins <a,b>` — install these plugins' runtime files *and* agent overlays (OpenCode only). Omitting the flag uninstalls: previously-synced plugin files are pruned.
- `--list-plugins` — print available plugins and exit.
- `--verify` — after syncing, verify SHA-256 checksums and file parity for every canonical skill on each synced platform, verify agent files, and run `opencode debug agent` on OpenCode agents to assert resolved permissions match composition. Unmanaged skills in shared destinations are left alone and do not fail verification.

**Selective skill sync flag:**
- `--skills <name[,name…]>` — comma-separated list of flattened skill names (e.g. `author-chapter,create-learning-repo`). Only those skills are synced; unknown names are an error. Nothing is pruned, and the manifest gains the skills that were installed. Combine with `--platforms` or a `--*-only` flag to choose platforms. Agent and plugin syncs still run unless you add `--only skills`.

**Replacing a skill you installed by hand:**
- `--adopt` — a folder in the destination that has the name of one of our skills, but is not in the manifest and differs from ours, belongs to you. The sync skips it, says so and exits with an error. With `--adopt` it is replaced and managed from then on.

**What a skill sync does:**
- Checks the frontmatter of the skills first (`name` matches the folder, `description` within 1,024 characters, no XML tags) and writes nothing if one is wrong, because platforms may reject such a skill.
- Compares checksums and copies only skills that changed. `--dry-run` shows the same comparison per skill (`unchanged`, `new`, or the number of files changed, added and removed) and creates nothing.
- Copies to a temporary folder beside the old version and swaps them at the end, so a failed copy leaves the installed skill as it was.

### `sync_opencode_skills.py`
Syncs skills to OpenCode global config (`~/.config/opencode/skills`).

**Usage:**
```bash
uv run scripts/sync_opencode_skills.py                            # Sync
uv run scripts/sync_opencode_skills.py --dry-run                  # Preview
uv run scripts/sync_opencode_skills.py --skills author-chapter  # One skill only
```

**Environment variables:**
- `OPENCODE_SKILLS` — Override destination (default: `~/.config/opencode/skills`)

### `sync_codex_skills.py`
Syncs skills to the user-wide location discovered by Codex CLI, the Codex IDE extension, and the ChatGPT desktop harness. The skill folders are copied without translation because Codex uses the same `SKILL.md` format and optional `scripts/`, `references/`, `assets/`, and `agents/openai.yaml` layout.

**Usage:**
```bash
uv run scripts/sync_codex_skills.py
uv run scripts/sync_codex_skills.py --dry-run
uv run scripts/sync_codex_skills.py --verify
uv run scripts/sync_codex_skills.py --skills author-chapter
```

**Environment variables:**
- `CODEX_SKILLS` — Override destination (default: `~/.agents/skills`)

This sync does not translate the Markdown files under `agents/`. Codex custom agents are TOML files in `~/.codex/agents/` that inherit the parent's sandbox and approval policy, so the per-command permission gates can't carry over; see "Platform standards".

### `sync_opencode_agents.py`
Composes and syncs agent definitions to the OpenCode global agent directory (`~/.config/opencode/agents`). The `agents/README.md` is not synced. An older sync wrote to the singular `agent/` folder, which OpenCode also reads; this sync removes its own files from there so no agent loads twice.

Base agents come from `agents/*/*.md`. When `--plugins` is passed, each selected plugin's overlays are merged in: frontmatter is deep-merged, and the overlay body is appended as a `## Capability: <plugin>` section. Agents with no overlay are copied verbatim. Composition happens in memory — nothing is written back into the repo.

**Usage:**
```bash
uv run scripts/sync_opencode_agents.py                                    # Base agents only
uv run scripts/sync_opencode_agents.py --dry-run                          # Preview
uv run scripts/sync_opencode_agents.py --plugins search-internet --verify # Compose + verify
uv run scripts/sync_opencode_agents.py --plugins search-internet \
    --print-composed orchestrator                                         # Inspect, write nothing
```

**Environment variables:**
- `OPENCODE_AGENTS` — Override destination (default: `~/.config/opencode/agents`)

### `sync_opencode_plugins.py`
Syncs the runtime files (e.g. `web-search.js`) of the plugins named in `--plugins` to `~/.config/opencode/plugins`. Reads each plugin's `plugin.json` manifest; with no `--plugins`, installs nothing and prunes anything previously installed.

Running this alone installs a tool **without** the agent overlays that constrain it — the script warns about this. Prefer `sync_all.py`, which drives both.

**Usage:**
```bash
uv run scripts/sync_opencode_plugins.py --plugins search-internet
uv run scripts/sync_opencode_plugins.py --dry-run
```

**Environment variables:**
- `OPENCODE_PLUGINS` — Override destination (default: `~/.config/opencode/plugins`)

### `plugins.py`
Not a sync script — the composition engine imported by the two above. Handles plugin discovery and manifest validation, frontmatter deep-merge with cross-plugin conflict detection, body-section appending, and manifest-scoped pruning.

### `common.py`
Shared helpers: destination resolution with env-var overrides, skill auto-discovery, the generic skill-copy routine, and exclusion patterns.

### `sync_cursor_skills.py`
Syncs skills to Cursor's global folder (`~/.cursor/skills`). Opt-in: `sync_all.py` runs it only when you choose Cursor.

**Usage:**
```bash
uv run scripts/sync_cursor_skills.py                            # Sync
uv run scripts/sync_cursor_skills.py --dry-run                  # Preview
uv run scripts/sync_cursor_skills.py --skills author-chapter  # One skill only
```

**Environment variables:**
- `CURSOR_SKILLS` — Override destination (default: `~/.cursor/skills`)

### `sync_cline_skills.py`
Syncs skills to Cline's global folder (`~/.cline/skills`). Opt-in: `sync_all.py` runs it only when you choose Cline.

**Usage:**
```bash
uv run scripts/sync_cline_skills.py                            # Sync
uv run scripts/sync_cline_skills.py --dry-run                  # Preview
uv run scripts/sync_cline_skills.py --skills author-chapter  # One skill only
```

**Environment variables:**
- `CLINE_SKILLS` — Override destination (default: `~/.cline/skills`)

### `sync_antigravity_skills.py`
Syncs skills to the Antigravity (Google Antigravity IDE) global config (`~/.gemini/config/skills`). Antigravity uses the same directory-of-skill-folders standard as OpenCode, so every discovered canonical skill folder is copied verbatim.

**Usage:**
```bash
uv run scripts/sync_antigravity_skills.py                            # Sync
uv run scripts/sync_antigravity_skills.py --dry-run                  # Preview
uv run scripts/sync_antigravity_skills.py --skills author-chapter  # One skill only
```

**Environment variables:**
- `ANTIGRAVITY_SKILLS` — Override destination (default: `~/.gemini/config/skills`)

### `sync_claude_skills.py`
Syncs skills to Claude Code global config (`~/.claude/skills`). Claude Code auto-discovers skills placed here across all projects and exposes them as slash commands or automatic capabilities.

**Usage:**
```bash
uv run scripts/sync_claude_skills.py                            # Sync
uv run scripts/sync_claude_skills.py --dry-run                  # Preview
uv run scripts/sync_claude_skills.py --skills author-chapter  # One skill only
```

**Environment variables:**
- `CLAUDE_SKILLS` — Override destination (default: `~/.claude/skills`)

### `sync_claude_agents.py`
Translates OpenCode `mode: subagent` agents into Claude Code's own subagent format and syncs them to `~/.claude/agents`. Only `executor.md` qualifies today — `orchestrator`/`ask` are `mode: primary`, and Claude Code's own top-level session is that equivalent, governed by `CLAUDE.md` rather than an agent file.

The translation maps `description` verbatim and `steps` → `maxTurns`. Claude Code subagent frontmatter has no per-command bash permission map, so the granular allow/ask/deny gates `executor.md` carries can't be represented there; a plain-language "ask before destructive commands" note is appended to the body instead.

**Usage:**
```bash
uv run scripts/sync_claude_agents.py           # Sync
uv run scripts/sync_claude_agents.py --dry-run # Preview
```

**Environment variables:**
- `CLAUDE_AGENTS` — Override destination (default: `~/.claude/agents`)

### `sync_antigravity_agents.py`
Copies the canonical `agents/ANTIGRAVITY_AGENTS.md` to Antigravity's single global instructions file (`~/.gemini/config/AGENTS.md`), fully overwriting it. Antigravity also supports custom subagents (`~/.gemini/config/agents/`), which this repo does not sync yet; the global file governs every agent session in the workspace, so it carries the same execution/verification standards as `executor.md`, phrased as standing rules rather than a per-agent prompt.

**Usage:**
```bash
uv run scripts/sync_antigravity_agents.py           # Sync
uv run scripts/sync_antigravity_agents.py --dry-run # Preview
```

**Environment variables:**
- `ANTIGRAVITY_AGENTS` — Override destination (default: `~/.gemini/config/AGENTS.md`)

## Platform standards

Checked against each platform's official docs on 2026-12-18. Skills use the shared Agent Skills format everywhere; agents and plugins differ by platform.

| Platform | Skills | Agents | Plugins | Global instructions |
|---|---|---|---|---|
| OpenCode (V1, V2) | `~/.config/opencode/skills/` ✓ | `~/.config/opencode/agents/*.md` ✓ (V1 `permission` map; V2 translates it in memory) | `~/.config/opencode/plugins/*.{js,ts}` ✓ | not synced |
| Claude Code | `~/.claude/skills/` ✓ | `~/.claude/agents/*.md`, `name` and `description` required ✓ | own plugin format, not synced | `~/.claude/CLAUDE.md`, not synced |
| Codex / ChatGPT | `~/.agents/skills/` ✓ | `~/.codex/agents/*.toml`, not synced | not synced | `~/.codex/AGENTS.md`, not synced |
| Antigravity | `~/.gemini/config/skills/` ✓ (App and CLI) | `~/.gemini/config/agents/*.md`, not synced | `~/.gemini/config/plugins/`, not synced | `~/.gemini/config/AGENTS.md` ✓ (App and CLI; the IDE reads `~/.gemini/AGENTS.md`) |
| Cursor (opt-in) | `~/.cursor/skills/` ✓ | not synced | not synced | not synced |
| Cline (opt-in) | `~/.cline/skills/` ✓ | not synced | not synced | not synced |

✓ marks what this repo syncs. Notes:

- OpenCode reads both the singular (`agent/`, `plugin/`) and plural folders; the docs use plural, so the sync writes there and removes its own older copies from the singular folders (`retire_legacy` in `plugins.py`), leaving any other file alone.
- OpenCode V2 does not run V1 plugins. `search-internet` uses the V1 plugin API, so it needs porting before you upgrade to OpenCode 2.
- `~/.agents/skills/` is also read by OpenCode and Antigravity, at lower priority than their own folders. The copies are identical, so this only matters if one platform is synced with an older version.
- Codex agents (TOML) and Antigravity subagents (Markdown with `name`, `description`, `tools`, `model`) are documented targets that `executor` could be translated to. Like the Claude Code translation, neither can carry the per-command bash gates; Codex agents inherit the parent's sandbox and approval policy.
- Cursor also reads `~/.claude/skills/` and `~/.agents/skills/`, so it may list a skill twice once its own folder is synced. Its own folder is the only one that syncs to Cursor's Cloud Agents. Cursor and Cline were added on 2026-12-28; the Cursor paths come from search excerpts, because its docs page could not be opened.

Sources: [OpenCode agents](https://opencode.ai/docs/agents/), [OpenCode plugins](https://opencode.ai/docs/plugins/), [OpenCode V1 migration](https://opencode.ai/docs/migrate-v1/), [Claude Code subagents](https://code.claude.com/docs/en/sub-agents), [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), [Codex skills](https://learn.chatgpt.com/docs/build-skills), [Antigravity customization discovery](https://antigravity.google/docs/customization-discovery/), [Antigravity subagents](https://antigravity.google/docs/subagents/), [Cursor skills](https://cursor.com/docs/skills), [Cline skills](https://docs.cline.bot/customization/skills).

## What Gets Synced

### Skills

All 9 skills from the repository are discovered from `skills/**/SKILL.md` and synced to OpenCode, Antigravity, Claude Code, and Codex/ChatGPT, and on request to Cursor and Cline:
- **2 Agent Session Management**: end-session, init-session
- **3 Content Creation**: content-crafter, image-studio, video-studio
- **2 Development**: lean-code, spec-plan
- **2 Learning**: author-chapter, create-learning-repo

### Agents

**OpenCode** — base agents, always synced → `~/.config/opencode/agents/`:
- `orchestrator.md` (primary), `executor.md` (subagent), `ask.md` (primary)

Plus, when a plugin is selected, that plugin's net-new agents and its overlays merged into the base agents above.

**Claude Code** — `executor.md` translated to Claude Code's subagent format → `~/.claude/agents/executor.md`. `orchestrator`/`ask` have no target (Claude Code's own session is the primary-agent equivalent).

**Antigravity** — one global file, `agents/ANTIGRAVITY_AGENTS.md`, synced verbatim → `~/.gemini/config/AGENTS.md`.

**Codex/ChatGPT, Cursor, Cline** — not synced; only skills sync there.

### Plugins (OpenCode only, opt-in)

| Plugin | Adds | Agents affected |
|---|---|---|
| `search-internet` | `web_search_tool` (Tavily → Firecrawl → self-hosted fallback) | new `researcher`; overlays on `orchestrator` (deny), `executor`, `ask` |

Plugins sync **only** when named in `--plugins`. See `plugins/README.md` for the composition model.

> A plugin tool is allow-by-default in every agent unless denied, so runtime files and overlays must install together. `--plugins` guarantees this.

## Build Artifacts Excluded

Never copied into a destination: `.venv/`, `__pycache__/`, `*.pyc`, `.pytest_cache/`, `node_modules/`, `.git/`, `.DS_Store`, `*.egg-info/`, `dist/`, `build/` (the set lives in `EXCLUSIONS` in `common.py`).

## Skill rename and removal safety

Each skills destination receives `.agent_skills_skills_manifest.json`, which records only folders previously installed by this repository's skill sync. On a later sync, folders in that manifest that no longer exist in the canonical source are pruned. This keeps renamed and removed skills aligned while preserving manually installed skill folders and other shared configuration. A first sync creates the manifest; it does not infer ownership of existing folders, and one with the name of our skill is left alone unless it is identical or you pass `--adopt`. Verification checks every canonical skill and reports stale manifest-owned folders, while allowing unmanaged skill folders in these shared destinations.

Skill names flatten at the destination, so the sync rejects duplicate folder names across categories before writing. `--dry-run` reports planned stale-folder removal without changing a destination.

## Typical Workflow

Every script supports `--dry-run`.

1. **Make changes** to skills in the repository
2. **Preview changes:**
   ```bash
   uv run scripts/sync_all.py --dry-run
   ```
3. **Sync when ready:**
   ```bash
   uv run scripts/sync_all.py
   ```
4. **Verify installation** in all locations:
   ```bash
   ls ~/.config/opencode/skills/
   ls ~/.config/opencode/agents/
   ls ~/.gemini/config/skills/ && cat ~/.gemini/config/AGENTS.md
   ls ~/.claude/skills/ && ls ~/.claude/agents/
   ls ~/.agents/skills/
   ls ~/.cursor/skills/ ~/.cline/skills/   # if you sync them
   ```
   or let the sync check every file: `uv run scripts/sync_all.py --verify`

## Environment Setup

### For Development
Edit skills, agents, and plugins directly in this repository, then sync.

### For Users
After syncing, content is available in:
- OpenCode skills: `~/.config/opencode/skills/`
- OpenCode agents: `~/.config/opencode/agents/`
- OpenCode plugins: `~/.config/opencode/plugins/`
- Antigravity skills: `~/.gemini/config/skills/`
- Antigravity global agent instructions: `~/.gemini/config/AGENTS.md`
- Claude Code skills: `~/.claude/skills/`
- Claude Code agents: `~/.claude/agents/`
- Codex / ChatGPT skills: `~/.agents/skills/`
- Cursor skills (opt-in): `~/.cursor/skills/`
- Cline skills (opt-in): `~/.cline/skills/`

## Troubleshooting

### Python / dependency errors
Run through `uv`, which resolves the PEP 723 dependency headers automatically:
```bash
uv run scripts/sync_all.py
```
A bare `python3` invocation fails with `ModuleNotFoundError: yaml` unless `pyyaml` is installed in the active environment.

### Plugin conflict error
`Plugin conflict on '<key>'` means two selected plugins set the same frontmatter key to different values. This is deliberate — permissions are security-relevant, so the sync refuses to silently pick one. Reconcile the overlays, or select only one of the two plugins.

### A plugin's tool isn't available in OpenCode
Confirm the runtime file landed and the agent resolves it:
```bash
ls ~/.config/opencode/plugins/
opencode debug agent researcher   # look for tools.web_search_tool
```
`@opencode-ai/plugin` must be resolvable from `~/.config/opencode/package.json`.

### "was not installed by this sync and differs"
The destination holds a skill with the same name that you or another tool put there. Move it away if you want to keep it, or run the sync again with `--adopt` to replace it.

### Destination Directory Doesn't Exist
Scripts automatically create destination directories if they don't exist. If you get permission errors, ensure you have write access to `~/.config/`, `~/.gemini/`, `~/.claude/`, `~/.agents/`, and, if you sync them, `~/.cursor/` and `~/.cline/`.

### Shared Parent Directories Caution
`~/.gemini/config/` and `~/.claude/` are **not** skills-only directories — they hold configs, history, and state used by other tooling. Sync scripts therefore only ever remove *individual* destination skill folders immediately before re-copying each skill. Never add a "clean" step that deletes the whole `~/.gemini/config/skills/` or `~/.claude/skills/` parent tree indiscriminately.

The same applies to agent and plugin pruning: each agent destination (`~/.config/opencode/agents/`, `~/.claude/agents/`) holds a `.agent_skills_manifest.json` recording only the files this tooling wrote, and pruning is restricted to that list. Nothing you or another tool placed there is ever touched.

`~/.gemini/config/AGENTS.md` is the one exception: it's a single file, not a directory of many, and syncing it is a full overwrite by design (a deliberate choice — see `sync_antigravity_agents.py`). If you hand-edit that file directly, your edits will be lost on the next sync; edit `agents/ANTIGRAVITY_AGENTS.md` in this repo instead.

### Override Destination Paths
Use environment variables to sync to custom locations:
```bash
OPENCODE_SKILLS=/custom/path uv run scripts/sync_opencode_skills.py
OPENCODE_AGENTS=/custom/path uv run scripts/sync_opencode_agents.py
OPENCODE_PLUGINS=/custom/path uv run scripts/sync_opencode_plugins.py
ANTIGRAVITY_SKILLS=/custom/path uv run scripts/sync_antigravity_skills.py
ANTIGRAVITY_AGENTS=/custom/path/AGENTS.md uv run scripts/sync_antigravity_agents.py
CLAUDE_SKILLS=/custom/path uv run scripts/sync_claude_skills.py
CLAUDE_AGENTS=/custom/path uv run scripts/sync_claude_agents.py
CODEX_SKILLS=/custom/path uv run scripts/sync_codex_skills.py
CURSOR_SKILLS=/custom/path uv run scripts/sync_cursor_skills.py
CLINE_SKILLS=/custom/path uv run scripts/sync_cline_skills.py
```

## Maintenance

- Scripts are maintained in `scripts/` directory of the repository
- Skills, agents, and plugins are all auto-discovered — there are no hardcoded lists to update when adding one
- Document any changes to the sync behavior in this README
