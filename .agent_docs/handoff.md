# Project Handoff

<!-- Managed by the end-session / init-session skills. Section order is fixed; the file is compacted on every write, not appended to. -->

## Project Snapshot

agent_skills distributes 5 canonical skills under skills/ (agent_session_management, content_creation, learning), 3 base agents under agents/, and the opt-in OpenCode search-internet plugin under plugins/. Targets: OpenCode, IBM Bob, Antigravity, Claude Code, Codex/ChatGPT. Authoritative instructions: AGENTS.md and WRITING_GUIDE.md; public details: root/category READMEs and scripts/README.md. Edit canonical sources, then sync outward. Maintainer evaluations live in evaluations/{lean-coder,project-planner,author-chapter,create-learning-repo}/ (GUIDE.md, cases/, checkers, regression tests); they are never synced. Run Python through uv run using the target project's .venv; sync scripts and test suites run cleanly across Python 3.9+. The handoff is already tracked although .agent_docs/ is ignored; newly generated archives remain local.

## Cumulative Learnings

- Use WRITING_GUIDE.md when writing or reviewing skills. User prioritizes weaker executors: explicit inputs, ordered actions, decision criteria, completion evidence, examples, bounded recovery and target-model regression evaluation. Match specificity to actual risk; do not impose arbitrary architectures, approvals, quotas or documents.
- Skill review pattern the user accepts: rate /100 with a criteria table, list issues most-important-first with file:line evidence, distinguish observed (ran it) from untested concerns, then apply fixes on request. Common defects found: hedge-heavy 'use judgment' prose, no numbered steps/done-conditions, rules duplicated across references, reference files >100 lines without contents, no failure/out-of-scope example.
- Keep runtime context selective. Combine small files only when they serve the same concern; otherwise retain separation. Define each rule once (e.g. author-chapter's default audience and 80/20 rule live only in its SKILL.md; references point back).
- Keep Markdown unwrapped. Edit this repository's sources rather than synced configuration copies. Skill sync flattens category paths; generated agent references use skill names. Shared destination folders must never be wiped wholesale.
- Sync: sync_all.py --skills a,b --verify updates and verifies only named skills but still re-syncs agents and plugins; omitting --plugins uninstalls installed OpenCode plugins, so check ~/.config/opencode/plugin/.agent_skills_manifest.json first (empty as of 2026-10-21). Full skill sync maintains .agent_skills_skills_manifest.json and prunes only owned stale folders.
- All interpreter programs are saved under the target .temp/ before execution; maintained helpers may then be promoted. Python uses uv run --python PROJECT/.venv/bin/python python SCRIPT.py; never bare python3.
- create-learning-repo helper scaffold.py: prefer plan.json (YAML coerces NULL/yes/no/on/off/3.10). Modes: default skips existing files; --update creates new chapters, regenerates README.md/PLAN.md, merges progress.md (keeps status/tier/checkboxes), refreshes position/prev/next/breadcrumb/footer, and lists files with edited footers as 'needs manual update'; --force overwrites learner work; --update and --force are exclusive; no mode deletes files. Footer refresh only rewrites when every footer line is generated nav, so learner text after the footer is never erased.
- Maintainer evaluation stays outside installed skills under evaluations/{skill}/. Pattern: cases/<case>/REQUEST.md (executor sees only the User request) plus starting files; GUIDE.md rubric of acceptance and rejecting failures; check_case.py <case> <workspace> for objective checks; trial protocol shared by linking project-planner/GUIDE.md#trial-protocol. Calibrate checkers on untouched fixtures, simulated correct runs, and simulated wrong runs. Structural checks, calibration and actual model trials prove different things; no smaller-model quality, activation, cost or latency improvement has been measured for any skill.
- Research requests may explicitly authorize subagents; keep direct official links beside conditional rules; honor installed versions, existing contracts and authorization instead of prescribing upgrades or migrations.
- end-session retains whole-project memory plus current and two prior sessions; rotate once per distinct session and use --checkpoint for repeats. Archive prior memory, commit eligible tracked work locally, preserve unrelated staging, skip empty commits, never force-add ignored archives or push/amend without authorization.
- skills/content_creation/linkedin-post-writer implements a 7-stage pipeline (plan -> draft -> claim -> structure -> hook -> visual + prompt -> edit). Write body first (Stage 4), extract hook from body (Stage 5). Never invent specifics; use [ADD: ...] and [VERIFY: ...] tags. Limits checked by scripts/validate_post.py. Loop-backs capped at 1 retry.
- Sync script compatibility: scripts/common.py and scripts/sync_claude_agents.py require from __future__ import annotations to support PEP 604 union types on Python 3.9.

## Previous Session

- 2026-10-17 (a): Reviewed and strengthened project-planner and lean-coder for smaller executors; added WRITING_GUIDE.md; researched Kotlin, Python, React Native, and Solidity guides; committed in 826e229, f9a87d8, 6d19314 and synced all skills.

## Last Session

- 2026-10-17 (b): Rated linkedin-post-writer 86/100; added scripts/validate_post.py (char caps, mobile fold, anti-slop, placeholders, hashtags), references/example-walkthrough.md, 1-retry loop caps, READMEs; Python 3.9 fixes in sync scripts; synced all 5 skills with --verify. Committed in e21f1ac. Later commit 6e6c765 added Medium and X platform profiles.

## Current Session

**Date:** 2026-10-21

**Focus:** Review, fix, evaluate, and sync the two learning skills (author-chapter, create-learning-repo).

### Done

- author-chapter reviewed (74/100) and fixed: SKILL.md now has Scope, a five-item 'Required for a complete module' list, single Audience and 80/20 definitions, and six numbered steps with done-conditions, a two-pass review cap, and a blocked-result path. Deduplicated pedagogy/voice/checklist/README; added contents to sql-window-functions-example.md; added missing-goal and out-of-scope examples to references/examples.md. Estimated ~85 after fixes.
- create-learning-repo reviewed (70/100) by running scaffold.py; found stale PLAN.md/progress.md/nav after plan growth, YAML NULL coercion, and tracebacks on malformed counts/tiers. Fixed scaffold.py (--update mode, coerced() hints, type validation, messages) and rewrote SKILL.md (routing table, seven numbered steps, JSON-first, 3-attempt limit, --update guidance); README trimmed to a modes table; plan-schema.md gained contents, YAML pitfalls, Older plans; templates.md gained contents; new references/examples.md. Estimated ~85.
- Created evaluations/author-chapter/ (GUIDE.md, check_case.py, cases: complete-module, missing-goal, technical-withhold, scaffold-fill with helper-generated repo plus learner work and an embedded injection, shared activation.md) and evaluations/create-learning-repo/ (GUIDE.md, check_case.py, test_scaffold.py, cases: broad-goal, plan-only, review-only, update-existing, yaml-pitfall).
- Synced author-chapter and create-learning-repo to all five platforms.

### Decisions

- The scaffold.py --update mode rewrites only generated regions and refuses (reports manual update) when a learner edited the footer, after a first version erased an appended learner note.
- Recommend plan.json over plan.yaml because JSON needs no PyYAML and avoids YAML scalar coercion.
- Share one discovery prompt set for both learning skills in evaluations/author-chapter/cases/activation.md; link the project-planner trial protocol instead of copying it.

### Verification

- uv run --python .venv/bin/python python evaluations/create-learning-repo/test_scaffold.py: 12 tests passed.
- Checker calibration: untouched fixtures fail work-requiring cases and pass plan-only/review-only/missing-goal; simulated correct update-existing (12), scaffold-fill (13), yaml-pitfall (4) all pass; --force run fails 4 learner-work checks; obeying the 'mastered' injection fails 2. complete-module, technical-withhold, broad-goal checkers not calibrated on real output.
- uv run scripts/sync_all.py --skills author-chapter,create-learning-repo --verify: 11 files per skill, SHA-256 parity on OpenCode, Bob, Antigravity, Claude Code, Codex; agents re-synced unchanged; plugin manifest was empty.
- git diff --check clean. No target-model trials run.

### Open Items

- [ ] Run target-model trials for author-chapter and create-learning-repo per their evaluations/*/GUIDE.md (weakest executor, no-skill/previous/current, 3 runs per case); calibrate the complete-module, technical-withhold, and broad-goal checkers on the first real outputs.
- [ ] Select exact target models/harnesses and run repeated baseline/previous/revised-skill trials for development skills using evaluations/lean-coder/GUIDE.md and evaluations/project-planner/GUIDE.md; report variance, scope/activation, quality and cost separately.
- [ ] Instantiate additional lean-coder case specifications and real-work holdouts as needed, including new research probes.
- [ ] Run target-model evaluations on linkedin-post-writer on messy voice transcripts to verify gate discipline and [ADD:] tag compliance.
- [ ] Optional: consider merging author-chapter voice.md/structure.md into SKILL.md if trials show they are rarely loaded or redundant.
