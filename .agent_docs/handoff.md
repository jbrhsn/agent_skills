# Project Handoff

<!-- Managed by the end-session / init-session skills. Section order is fixed; the file is compacted on every write, not appended to. -->

## Project Snapshot

agent_skills distributes 5 canonical skills under skills/ (agent_session_management, content_creation, learning), 3 base agents under agents/, and the opt-in OpenCode search-internet plugin under plugins/. Targets: OpenCode, IBM Bob, Antigravity, Claude Code, Codex/ChatGPT. Authoritative instructions: AGENTS.md and WRITING_GUIDE.md; public details: root/category READMEs and scripts/README.md. Edit canonical sources, then sync outward. Run Python through uv run using the target project's .venv; sync scripts and test suites run cleanly across Python 3.9+. The handoff is already tracked although .agent_docs/ is ignored; newly generated archives remain local.

## Cumulative Learnings

- Use WRITING_GUIDE.md when writing or reviewing skills. User prioritizes weaker executors: explicit inputs, ordered actions, decision criteria, completion evidence, examples, bounded recovery and target-model regression evaluation. Match specificity to actual risk; do not impose arbitrary architectures, approvals, quotas or documents.
- Keep runtime context selective. Combine small files only when they serve the same concern; otherwise retain separation. project-planner surface questions were merged into references/interview.md; requirements, interfaces, verification, domains and learning stay separate. lean-coder retains separate language/domain references plus one shared verification guide.
- Keep Markdown unwrapped. Edit this repository's sources rather than synced configuration copies. Skill sync flattens category paths; generated agent references use skill names. Shared destination folders must never be wiped wholesale.
- Sync skills through canonical per-platform scripts. Full skill sync maintains .agent_skills_skills_manifest.json and prunes only owned stale folders. --skills limits updates and verification without rewriting the full manifest. Unrelated installed skills are preserved. sync_all.py also touches agents/plugins, so use per-platform skill scripts when the request is skills-only.
- All interpreter programs are saved under the target .temp/ before execution; maintained helpers may then be promoted. Python uses uv run --python PROJECT/.venv/bin/python python SCRIPT.py.
- Maintainer evaluation stays outside installed skills under evaluations/{skill}/. Structural checks, fixture/reference-repair discrimination, author walkthroughs and actual model trials prove different things. No smaller-model quality, activation, cost or latency improvement has been measured.
- Research requests may explicitly authorize subagents; keep direct official links beside conditional rules; honor installed versions, existing contracts and authorization instead of prescribing upgrades or migrations.
- end-session retains whole-project memory plus current and two prior sessions; rotate once per distinct session and use --checkpoint for repeats. Archive prior memory, commit eligible tracked work locally, preserve unrelated staging, skip empty commits, never force-add ignored archives or push/amend without authorization.
- skills/content_creation/linkedin-post-writer implements a 7-stage pipeline (plan -> draft -> claim -> structure -> hook -> visual + prompt -> edit). Order constraint: write body first (Stage 4), extract hook from body (Stage 5). Never invent specifics; use [ADD: ...] and [VERIFY: ...] tags. Anti-slop, mobile-fold (~140 chars), and character limits are checked deterministically via scripts/validate_post.py. Bounded loop-backs are capped at 1 retry.
- Sync script compatibility: scripts/common.py and scripts/sync_claude_agents.py require from __future__ import annotations to support PEP 604 union types on Python 3.9.

## Previous Session

- 2026-10-11: Refined lean-coder task modes, completion/blocker rules and 17 original runtime guides; moved its 14-case evaluation protocol outside runtime context into evaluations/lean-coder/GUIDE.md. Changes committed in b0e0f35; handoff saved in 3b879bf.

## Last Session

- 2026-10-17: Reviewed and strengthened project-planner and lean-coder for smaller executors; added WRITING_GUIDE.md; researched Kotlin, Python, React Native, and Solidity guides; committed in 826e229, f9a87d8, 6d19314 and synced all skills across platforms.

## Current Session

**Date:** 2026-10-17

**Focus:** Evaluate and enhance linkedin-post-writer skill, add deterministic validator and walkthrough, update sync tooling, and sync all skills.

### Done

- Evaluated new skill skills/content_creation/linkedin-post-writer against WRITING_GUIDE.md and rated 86/100 across 6 core criteria.
- Implemented deterministic Python validator scripts/validate_post.py enforcing 3,000 max character cap, mobile-fold cutoffs (~140 chars / ~3 lines), anti-slop pattern scanning, placeholder detection ([ADD:], [VERIFY:], [HOOK]), and hashtag checks.
- Authored comprehensive calibration walkthrough reference (references/example-walkthrough.md) demonstrating complete pipeline execution from raw user voice memo to delivered post.
- Bounded recursive loops in SKILL.md to a maximum of 1 retry before escalating or delivering conditionally, preventing execution deadlock on weaker models.
- Authored human-facing READMEs for skills/content_creation/linkedin-post-writer/README.md and skills/content_creation/README.md.
- Added from __future__ import annotations to scripts/common.py and scripts/sync_claude_agents.py to ensure union type syntax functions across Python 3.9+.
- Updated AGENTS.md, README.md, and scripts/README.md to document 5 skills across 3 categories.
- Synced all 5 skills across all 5 platforms (OpenCode, IBM Bob, Antigravity, Claude Code, Codex/ChatGPT) via scripts/sync_all.py --verify with 100% SHA-256 parity.

### Decisions

- Move character counting and anti-slop regex detection into a deterministic stdlib script rather than relying on LLM estimation.
- Enforce strict single-retry ceiling on pipeline stage failure loops (3->2, 5->3, 7->2) to bound autonomous execution cost and avoid circular hallucinations.
- Keep all Markdown prose unwrapped across all content_creation files adhering strictly to AGENTS.md.

### Verification

- python3 scripts/validate_post.py tested directly and against example-walkthrough.md output; passed all assertions.
- Verified unwrapped markdown format (0 multi-line prose paragraphs) and link resolution across all 19 content_creation markdown files.
- python3 scripts/test_sync_skills.py passed all 6 regression tests.
- sync_all.py --verify completed with code 0; 100% SHA-256 parity verified for all 5 skills on OpenCode, IBM Bob, Antigravity, Claude Code, and Codex/ChatGPT.

### Open Items

- [ ] Select exact target models/harnesses and run repeated baseline/previous/revised-skill trials for development skills. Use evaluations/lean-coder/GUIDE.md and evaluations/project-planner/GUIDE.md; report variance, scope/activation, quality and cost separately.
- [ ] Instantiate additional lean-coder case specifications and real-work holdouts as needed, including new research probes.
- [ ] Run target-model evaluations on linkedin-post-writer across target executors (e.g., Claude 3.5 Sonnet, GPT-4o, Gemini 1.5 Flash) on messy voice transcripts to verify gate discipline and [ADD:] tag compliance.
