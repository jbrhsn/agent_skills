# Project Handoff

<!-- Managed by the end-session / init-session skills. Section order is fixed; the file is compacted on every write, not appended to. -->

## Project Snapshot

agent_skills distributes 6 canonical skills under skills/ (agent_session_management, learning, development), 3 base agents under agents/, and the opt-in OpenCode search-internet plugin under plugins/. Targets: OpenCode, IBM Bob, Antigravity, Claude Code, Codex/ChatGPT. Authoritative instructions: AGENTS.md and WRITING_GUIDE.md; public details: root/category READMEs and scripts/README.md. Edit canonical sources, then sync outward. Run Python through uv run with a project-local environment: the existing .venv uses Python 3.9; sync tooling requires 3.11+, available with PyYAML at .temp/lean-coder-validation/.venv. The handoff is already tracked although .agent_docs/ is ignored; newly generated archives remain local.

## Cumulative Learnings

- Use WRITING_GUIDE.md when writing or reviewing skills. User prioritizes weaker executors: explicit inputs, ordered actions, decision criteria, completion evidence, examples, bounded recovery and target-model regression evaluation. Match specificity to actual risk; do not impose arbitrary architectures, approvals, quotas or documents.
- Keep runtime context selective. Combine small files only when they serve the same concern; otherwise retain separation. project-planner surface questions were merged into references/interview.md; requirements, interfaces, verification, domains and learning stay separate. lean-coder retains separate language/domain references plus one shared verification guide.
- Keep Markdown unwrapped. Edit this repository's sources rather than synced configuration copies. Skill sync flattens category paths; generated agent references use skill names. Shared destination folders must never be wiped wholesale.
- Sync skills through canonical per-platform scripts. Full skill sync maintains .agent_skills_skills_manifest.json and prunes only owned stale folders. --skills limits updates and verification without rewriting the full manifest. Unrelated installed skills are preserved. sync_all.py also touches agents/plugins, so use per-platform skill scripts when the request is skills-only.
- All interpreter programs are saved under the target .temp/ before execution; maintained helpers may then be promoted. Python uses uv run --python PROJECT/.venv/bin/python python SCRIPT.py. Use the existing compatible .temp/lean-coder-validation/.venv for sync tooling; do not overwrite the Python 3.9 .venv just to run it.
- Maintainer evaluation stays outside installed skills under evaluations/{skill}/. Structural checks, fixture/reference-repair discrimination, author walkthroughs and actual model trials prove different things. No smaller-model quality, activation, cost or latency improvement has been measured.
- Research requests may explicitly authorize subagents; this session used three for primary-source research across Kotlin/Android, Python, React Native/Expo and Solidity/OpenZeppelin. Keep direct official links beside conditional rules; honor installed versions, existing contracts and authorization instead of prescribing upgrades or migrations.
- end-session retains whole-project memory plus current and two prior sessions; rotate once per distinct session and use --checkpoint for repeats. Archive prior memory, commit eligible tracked work locally, preserve unrelated staging, skip empty commits, never force-add ignored archives or push/amend without authorization.

## Previous Session

- 2026-09-26: Standardized uv plus project-local Python environments and save-first .temp/ execution across canonical skills and agent guidance. Added Node/npm and shell references and sync regression tests.

## Last Session

- 2026-10-11: Refined lean-coder task modes, completion/blocker rules and all 17 original runtime guides; moved its 14-case evaluation protocol outside runtime context into evaluations/lean-coder/GUIDE.md. Changes committed in b0e0f35; handoff saved in 3b879bf.
- Validated metadata, 29 local links and isolated sync; then synced all 6 skills and agents with verification across five platforms. Target-model behavioral comparisons remained open. The temporary skill-creator master prompt was subsequently removed during the current session.

## Current Session

**Date:** 2026-10-17

**Focus:** Review and strengthen project-planner and lean-coder for smaller executors; research four language/platform guides; sync all skills.

### Done

- Created root WRITING_GUIDE.md from Anthropic authoring guidance and the user's weaker-executor principles, and linked it from AGENTS.md.
- Reviewed every project-planner reference/template, then added workflow completion conditions, concrete discovery/requirements/interface/testing/domain/learning rules and examples, aligned templates, and merged uiux-interview.md into interview.md. Added standard-library scripts/validate_plan.py for supported Markdown links/fragments plus optional explicit dependency-graph validation. See commit 826e229.
- Added evaluations/project-planner/ with six synthetic planning/discovery case files, evaluation protocol and test_validate_plan.py. The cases are prepared inputs/rubrics, not completed target-model trials.
- Reviewed lean-coder and strengthened its workflow, prerequisites, failure/retry decisions, debugging no-progress path, all 11 language/platform guides and three domain guides. Added selectively loaded references/verification/GUIDE.md; runtime now has 18 guides. See commit f9a87d8.
- Added frozen lean-coder task snapshots for formatter, authorization/replay, review-only and missing-prerequisite cases. check_case.py, check_fixtures.py, snapshots.json and evaluator-only reference-repairs/ make local acceptance discrimination repeatable; the broader 14-case protocol remains documented.
- Researched official sources with three subagents and extended Python, Kotlin, React Native and Solidity references with implementation decisions, compatibility limits, verification and citations. Added maintainer probes and updated README; committed in 6d19314, current HEAD before this handoff.
- Finally synced all 6 repository skills to all five platforms using canonical per-platform skill scripts with --verify. This last operation was skills-only; agents/plugins were not changed. Working tree was clean before the handoff update; implementation commits were already present.

### Decisions

- Do not infer dependency edges from arbitrary plan prose. project-planner's graph index is optional and explicitly structured; semantic coverage/readiness still requires review.
- Keep evaluation fixtures and expected repairs out of executor context and installed skills. Reference repairs are human/evaluator-owned implementations, not evidence of model effectiveness.
- Research-driven expansions retain existing versions, architecture and public contracts. No new runtime dependencies or forced migrations were added.

### Verification

- project-planner: metadata/routing/local links passed; all 10 validator regression tests passed under Python 3.9 and 3.11. Runtime has 20 files after discovery consolidation. Structural checker does not establish semantic coverage or application readiness.
- lean-coder: metadata passed; all 36 local links across 25 runtime/evaluation Markdown files resolved; all 18 guides directly routed. .temp/lean-coder-validation/check_package.py passed master dry run, isolated file-set/SHA-256 parity on all five platforms and seeded retired-guide removal.
- uv run --python .venv/bin/python python evaluations/lean-coder/check_fixtures.py passed snapshot hashes, rejection of original formatter/ledger/normalizer defects, acceptance of reference repairs, and review-only mutation guard. Also passed on the compatible Python 3.11 environment. SQLite fixtures use a real local store; native devices, remote services and model trials were not exercised.
- Final all-skill sync: uv run --python .temp/lean-coder-validation/.venv/bin/python python .temp/sync_all_skills.py passed all 6 skills across OpenCode, Bob, Antigravity, Claude and Codex/ChatGPT with 100% SHA-256/file-set parity. .temp/sync_lean_coder.py and sync_project_planner.py provide focused previews/verified syncs. Temporary wrappers are ignored local conveniences, not maintained project tooling.
- git diff --check passed for changes. Implementation/research commits 826e229, f9a87d8 and 6d19314 were already present with a clean tree before saving session memory.

### Open Items

- [ ] Select exact target models/harnesses and run repeated baseline/previous/revised-skill trials for both development skills. Use evaluations/lean-coder/GUIDE.md and evaluations/project-planner/GUIDE.md; report variance, scope/activation, quality and cost separately. This carries forward the previous session's unresolved empirical validation.
- [ ] Instantiate additional lean-coder case specifications and real-work holdouts as needed, including new research probes. Current four code snapshots do not cover all languages/platforms; native/device, Solidity compiler integration and domain environments require their own evidence before claiming correctness or model-performance gains.
