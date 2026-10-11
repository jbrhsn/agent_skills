# Project Handoff

<!-- Managed by the end-session / init-session skills. Section order is fixed; the file is compacted on every write, not appended to. -->

## Project Snapshot

agent_skills is a curated distribution repository with 6 canonical skills under skills/ (agent_session_management, learning, development), 3 base agent definitions under agents/, and the optional OpenCode search-internet plugin under plugins/. Canonical content syncs to OpenCode, IBM Bob, Antigravity, Claude Code, and Codex/ChatGPT through scripts/sync_all.py and platform-specific scripts. Python tooling uses uv run with the target project's local .venv; this repository's checked-in .venv is Python 3.9, while current sync helpers require Python 3.11+, so use an isolated compatible validation environment when needed. Repository rules live in AGENTS.md; root README.md and category READMEs describe the public collection.

## Cumulative Learnings

- Treat skills as adaptable guidance: express outcomes, evidence, and safety constraints clearly while avoiding mandatory phases, arbitrary quotas, fixed formats, or stop conditions that reduce agent performance without a correctness reason.
- Keep canonical changes inside this repository and sync outward; never edit generated destination copies as repository work. Markdown prose remains unwrapped, one physical line per paragraph.
- Session helpers require uv. If uv is missing, ask before installing it; do not silently fall back to bare Python. .agent_docs/handoff.md stores compact whole-project memory plus Current Session and two concrete prior sessions, rotating once per distinct session while checkpoints preserve the window.
- end-session saves memory and then creates a local Git commit for eligible session changes. Preserve unrelated edits and staging, respect ignored memory, skip empty commits, and do not push or amend unless separately requested.
- Skill destinations are shared. Sync records only its own folders in .agent_skills_skills_manifest.json, prunes only folders in that manifest, and verifies all canonical skill trees by SHA-256 without failing for user-installed folders. Duplicate flattened skill names are rejected.
- Development skills route by project domain and failure mode; session management preserves and restores project memory; learning skills scaffold curricula and author deep educational chapters.
- All Python skill helpers run through uv run with the target project's .venv. Newly authored executable programs are saved under .temp/, which is ignored by Git and excluded from skill sync. Node/npm and shell execution follow the target project's declared toolchain and saved-file rule.
- lean-coder uses a short operational entrypoint and selectively loaded language/domain references. Maintainer evaluation belongs outside the installed skill under evaluations/lean-coder/, so it does not consume runtime context.
- For validation in this repository, use the isolated Python 3.11 environment at .temp/lean-coder-validation/.venv when needed; it contains PyYAML and can run sync helpers that reject the repository's Python 3.9 environment.

## Previous Session

- 2026-09-20: Created video-production pipeline and media setup in content-creation. Implemented PEP 723 TTS and timestamp scripts, Remotion scaffolder, voice reference, and live sync validation.

## Last Session

- 2026-09-26: Standardized project-local Python environments and reusable-script execution across canonical skills. Implemented uv run plus target .venv guidance, save-first .temp/ policy in AGENTS.md and executor agents, Node/npm and shell references, and sync regression tests.

## Current Session

**Date:** 2026-10-11

**Focus:** Refine lean-coder and its reference guides, evaluate its package, and synchronize all global destinations.

### Done

- Refined skills/development/lean-coder/SKILL.md with explicit task modes, decision priorities, completion/blocker criteria, and proportionate verification.
- Reviewed and improved all 17 runtime guides under skills/development/lean-coder/references/, covering commit/retry boundaries, data replay, SQL null semantics, async ownership, lifecycle races, artifact compatibility, and domain-specific verification.
- Moved maintainer evaluation from the installed reference tree to evaluations/lean-coder/GUIDE.md, expanded it to 14 weighted behavioral cases, and documented static validation limits.
- Added SKILL_CREATOR_MASTER_PROMPT.md as the supplied architecture reference and committed all Lean Coder changes in b0e0f35 (Refactor and enhance various guides for lean coder skills).
- Synced all 6 canonical skills and agent definitions to OpenCode, IBM Bob, Antigravity, Claude Code, and Codex/ChatGPT using scripts/sync_all.py --verify.

### Decisions

- Kept runtime instructions lean and selectively loaded; no extra runtime scripts or dependencies were introduced because project-specific checks remain the appropriate deterministic verification mechanism.
- Preserved language/domain guide structure while adding targeted decision points instead of universal architecture prescriptions.
- Used a temporary Python 3.11 validation environment because the repository .venv is Python 3.9 and cannot import the sync tooling's modern type annotations.

### Verification

- Skill Creator quick_validate.py passed for lean-coder.
- Local package checks passed: 29 local links resolve, all 17 guides route from SKILL.md, sync_all.py --dry-run passed, and isolated per-platform sync checks passed with SHA-256/file parity and retired-guide removal.
- Global uv run --python .temp/lean-coder-validation/.venv/bin/python python scripts/sync_all.py --verify passed: all 6 skills verified across five platforms; OpenCode agent resolution, Antigravity agent parity, and Claude executor parity passed.
- git diff --check passed before commit; the working tree was clean when this handoff was prepared.

### Open Items

- [ ] Run paired behavioral trials on frozen real or synthetic task snapshots to measure Lean Coder quality, activation, cost, and latency against the evaluation rubric; these model-performance claims remain unmeasured.
