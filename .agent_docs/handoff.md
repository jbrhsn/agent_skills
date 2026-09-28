# Project Handoff

<!-- Managed by the end-session / init-session skills. Section order is fixed; the file is compacted on every write, not appended to. -->

## Project Snapshot

agent_skills is a curated distribution repository with 6 canonical skills under skills/ (in agent_session_management, learning, development), 3 base agent definitions under agents/, and the optional OpenCode search-internet plugin under plugins/. Canonical content syncs to OpenCode, IBM Bob, Antigravity, Claude Code, and Codex/ChatGPT through scripts/sync_all.py and platform-specific scripts. Python tooling must use uv run with the target project's local .venv. Primary validation: uv run scripts/sync_all.py --dry-run; use --verify when destination harnesses are available. Skills flatten from category directories to destination skills/{name}/. Repository rules live in AGENTS.md; root README.md and category READMEs describe the public collection.

## Cumulative Learnings

- Treat skills as adaptable guidance: express outcomes, evidence, and safety constraints clearly while avoiding mandatory phases, arbitrary quotas, fixed formats, or stop conditions that reduce agent performance without a correctness reason.
- Keep canonical changes inside this repository and sync outward; never edit generated destination copies as repository work. Markdown prose remains unwrapped, one physical line per paragraph.
- Session helpers require uv. If uv is missing, ask before installing it; do not silently fall back to bare Python. .agent_docs/handoff.md stores compact whole-project memory plus Current Session and two concrete prior sessions, rotating once per distinct session while checkpoints preserve the window.
- end-session saves memory and then creates a local Git commit for eligible session changes. Preserve unrelated edits and staging, respect ignored memory, skip empty commits, and do not push or amend unless separately requested.
- Skill destinations are shared. Sync records only its own folders in .agent_skills_skills_manifest.json, prunes only folders in that manifest, and verifies all canonical skill trees by SHA-256 without failing for user-installed folders. Duplicate flattened skill names are rejected.
- Development skills route by project domain and failure mode; session management preserves and restores project memory; learning skills scaffold curricula and author deep educational chapters.
- All Python skill helpers run through uv run with the target project's .venv. Newly authored executable programs are saved under .temp/, which is ignored by Git and excluded from skill sync. Node/npm and shell execution follow the target project's declared toolchain and saved-file rule.

## Previous Session

- 2026-09-20: Created video-production pipeline and media setup in content-creation. Implemented PEP 723 TTS and timestamp scripts, Remotion scaffolder, voice reference, and live sync validation.

## Last Session

- 2026-09-26: Standardized project-local Python environments and reusable-script execution across canonical skills. Implemented uv run plus target .venv guidance, save-first .temp/ policy in AGENTS.md and executor agents, Node/npm and shell references, and sync regression tests.

## Current Session

**Date:** 2026-09-28

**Focus:** Remove all skills under skills/content-creation, update repo docs, and sync/prune across all platforms.

### Done

- Removed all 8 skills under skills/content-creation/ (content-fact-checker, content-strategy, idea-research, keyword-research, linkedin-post-writer, medium-article-writer, medium-image-prompts, x-post-writer) and the directory.
- Removed obsolete scripts/test_content_research.py which tested the deleted content-creation helpers.
- Updated AGENTS.md and root README.md architecture summaries and skill counts (from 13/15 to 6 canonical skills across 3 categories).
- Executed uv run scripts/sync_all.py --verify: verified 100% SHA-256 parity for all 6 remaining skills and pruned all 8 deleted skills across OpenCode, IBM Bob, Antigravity, Claude Code, and Codex/ChatGPT.
- Audited all global skill locations and confirmed zero obsolete skills remain.

### Decisions

- Manifest-scoped pruning cleanly removed all retired skills from destination environments without touching unmanaged user skills (e.g. find-skills in Codex, .trash/synced in Claude Code).
- Obsolete unit test suite test_content_research.py was removed along with the corresponding source scripts to keep test discovery green.

### Verification

- uv run python -m unittest discover -s scripts: 14 tests passed (test_sync_skills.py, test_learning_scaffold.py).
- uv run scripts/sync_all.py --verify: 6 skills x 100% SHA-256 parity on all 5 platforms; opencode debug agent verified.
- Live inspection of ~/.config/opencode/skills, ~/.bob/skills, ~/.gemini/config/skills, ~/.claude/skills, ~/.agents/skills confirmed no obsolete skills.

### Open Items

_None._
