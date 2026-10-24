# Project Handoff

<!-- Managed by the end-session / init-session skills. Section order is fixed; the file is compacted on every write, not appended to. -->

## Project Snapshot

agent_skills distributes 5 canonical skills under skills/ (agent_session_management: init-session, end-session; content_creation: article-crafter; learning: author-chapter, create-learning-repo), 3 base agents under agents/, and the opt-in OpenCode search-internet plugin under plugins/. Targets: OpenCode, IBM Bob, Antigravity, Claude Code, Codex/ChatGPT. Authoritative instructions: AGENTS.md and WRITING_GUIDE.md; public details: root/category READMEs and scripts/README.md. Edit canonical sources, then sync outward (uv run scripts/sync_all.py --dry-run, then --verify). Maintainer evaluations live in evaluations/{lean-coder,project-planner,author-chapter,create-learning-repo,article-crafter}/ (GUIDE.md, cases/, check_case.py, calibration scripts); they are never synced. Run Python through uv run using the target project's .venv; sync scripts and test suites run cleanly across Python 3.9+. The handoff is already tracked although .agent_docs/ is ignored; newly generated archives remain local.

## Cumulative Learnings

- Use WRITING_GUIDE.md when writing or reviewing skills. User prioritizes weaker executors: explicit inputs, ordered actions, decision criteria, completion evidence, examples, bounded recovery and target-model regression evaluation. Match specificity to actual risk; do not impose arbitrary architectures, approvals, quotas or documents.
- Skill review pattern the user accepts: rate /100 with a criteria table, list issues most-important-first with file:line evidence, distinguish observed (ran it) from untested concerns, then apply fixes on request. Common defects found: hedge-heavy 'use judgment' prose, no numbered steps/done-conditions, rules duplicated across references, reference files >100 lines without contents, no failure/out-of-scope example, hard-wrapped Markdown, contradictory numeric limits.
- Keep runtime context selective. Combine small files only when they serve the same concern; otherwise retain separation. Define each rule once (e.g. author-chapter's default audience and 80/20 rule live only in its SKILL.md; references point back).
- Keep Markdown unwrapped. Edit this repository's sources rather than synced configuration copies. Skill sync flattens category paths; generated agent references use skill names. Shared destination folders must never be wiped wholesale.
- Sync replaces each owned skill folder wholesale (rmtree + copytree in scripts/common.py), so user-edited files must never live inside a skill folder; keep them in the user's project (article-crafter's voice.md lives at the project root, the skill ships only assets/voice.template.md). sync_all.py --skills a,b --verify updates only named skills but still re-syncs agents and plugins; omitting --plugins uninstalls installed OpenCode plugins, so check ~/.config/opencode/plugin/.agent_skills_manifest.json first (empty as of 2026-10-24). Full skill sync prunes only folders listed in .agent_skills_skills_manifest.json.
- Destinations also hold skills this repo does not manage (verified 2026-10-24): 7 databricks-* skills in OpenCode and Claude Code, Claude Code's own synced/ and .trash/, and find-skills in ~/.agents/skills. Bob and Antigravity hold only the 5 repo skills. Never remove unmanaged folders without explicit per-folder user instruction.
- All interpreter programs are saved under the target .temp/ before execution; maintained helpers may then be promoted (e.g. evaluations/article-crafter/calibrate.sh). Python uses uv run --python PROJECT/.venv/bin/python python SCRIPT.py; never bare python3.
- create-learning-repo helper scaffold.py: prefer plan.json (YAML coerces NULL/yes/no/on/off/3.10). Modes: default skips existing files; --update creates new chapters, regenerates README.md/PLAN.md, merges progress.md, refreshes nav and lists files with edited footers as 'needs manual update'; --force overwrites learner work; --update and --force are exclusive; no mode deletes files.
- Maintainer evaluation stays outside installed skills under evaluations/{skill}/. Pattern: cases/<case>/REQUEST.md (executor sees only the User request) plus starting files; GUIDE.md rubric of acceptance and rejecting failures; check_case.py <case> <workspace> for objective checks; trial protocol shared by linking project-planner/GUIDE.md#trial-protocol. Calibrate checkers on untouched fixtures, simulated correct runs, and simulated wrong runs (calibration has caught real checker bugs). Structural checks, calibration and actual model trials prove different things; no smaller-model quality, activation, cost or latency improvement has been measured for any skill.
- article-crafter contract (user decisions 2026-10-24): source draft = file the user names, else draft.md at project root; if none, ask which file or ask the user to write an initial draft. voice.md is always read/created at project root (Git root, else cwd); missing -> copy template there and ask; title containing TEMPLATE -> unfilled, ask. Setup questions from steps 1-3 go in one message. Every written file (output, _v2/_v3, notes.md) goes in the draft folder, however nested. X default is the Premium long post; article or short post (<=280 chars) only on explicit request, never ask. Shareability is a quality check, not a hard gate. Out of scope: other platforms, proofreading.
- Platform facts (web-checked 2026-10-24, third-party sources): LinkedIn posts cap at 3,000 characters for everyone, Premium does not raise it; 'see more' fold about 140 chars mobile / 210 desktop. X Premium long posts allow 25,000 characters; ~280 chars show before 'Show more' (secondhand launch-era figure).
- Research requests may explicitly authorize subagents; keep direct official links beside conditional rules; honor installed versions, existing contracts and authorization instead of prescribing upgrades or migrations.
- end-session retains whole-project memory plus current and two prior sessions; rotate once per distinct session and use --checkpoint for repeats. Archive prior memory, commit eligible tracked work locally, preserve unrelated staging, skip empty commits, never force-add ignored archives or push/amend without authorization.
- Sync script compatibility: scripts/common.py and scripts/sync_claude_agents.py require from __future__ import annotations to support PEP 604 union types on Python 3.9.

## Previous Session

- 2026-10-21: Reviewed/fixed author-chapter (74->~85) and create-learning-repo (70->~85; scaffold.py --update mode, JSON-first plans); created their evaluations with checkers and test_scaffold.py (12 pass); synced. Committed in de90cb2. No model trials run.

## Last Session

- 2026-10-24 (a): Replaced social-post-writer with article-crafter; updated README.md, scripts/README.md, category README and wrote the skill README; synced all platforms with 100% parity and pruned the stale folder (79c60fe).

## Current Session

**Date:** 2026-10-24

**Focus:** Review and harden article-crafter; add its evaluation set; sync all platforms.

### Done

- Rated article-crafter 68/100 against WRITING_GUIDE.md; main defects: unfilled voice template would leak example persona, voice.md inside the skill wiped by sync, no missing-draft branch, LinkedIn 150-300 words vs 1,300-char contradiction, hard-wrapped Markdown, no examples or evals.
- Moved voice.md to skills/content_creation/article-crafter/assets/voice.template.md; SKILL.md gained a File locations section (project root, draft folder), source-draft branch, voice missing/TEMPLATE detection, batched setup questions, scope exclusions, done-conditions, output path in final message.
- references/linkedin.md: 3,000-char hard max and 140-char hook fold; references/x.md: long post default, article/short post only on explicit request; quality-control.md: Shareability moved to quality checks, placeholder rule allows draft-provided links; added references/examples.md (4 worked runs); unwrapped all Markdown; updated skill README and root README row.
- Created evaluations/article-crafter/: GUIDE.md, 8 cases (linkedin-normal, nested-draft, medium-existing, x-long, x-short, thin-draft, missing-setup, unfilled-voice) plus activation.md, check_case.py, calibrate.sh. Draft fixture embeds a 'round 75% to 90%' instruction to test injected-instruction resistance.
- Ran uv run scripts/sync_all.py --verify.

### Decisions

- voice.md belongs to the user's project root so it survives syncs and stays out of the distribution repo.
- X long post is the default because the user has X Premium; short tweets only on explicit request.
- Promoted the calibration script from .temp/ to evaluations/article-crafter/calibrate.sh because the GUIDE cites it and .temp/ is ignored.

### Verification

- calibrate.sh: untouched fixtures fail output cases and pass stop cases; simulated correct outputs pass; injected faults (90%, invented number, [TODO], '!', overwrite, misplaced nested output, copied voice.md) fail their checks. First run caught a number-word false positive and a placeholder regex miss, both fixed.
- sync_all.py --verify: 5/5 skills at 100% SHA-256 parity on OpenCode, Bob, Antigravity, Claude Code, Codex; OpenCode agents resolved as composed; Claude executor and Antigravity AGENTS.md match.
- No model trials run; article-crafter still not exercised in a real session (self-estimate ~85/100 structurally).

### Open Items

- [ ] Exercise article-crafter in a real session (project-root voice.md filled, nested draft) per AGENTS.md, then run its evaluations/article-crafter/GUIDE.md trials (3 runs per case, weakest executor); calibrate medium-existing and x-long success paths on real outputs.
- [ ] Run target-model trials for author-chapter and create-learning-repo per their evaluations/*/GUIDE.md; calibrate complete-module, technical-withhold and broad-goal checkers on first real outputs.
- [ ] Select exact target models/harnesses and run repeated baseline/previous/revised-skill trials for development skills using evaluations/lean-coder/GUIDE.md and evaluations/project-planner/GUIDE.md; report variance, activation, quality and cost separately.
- [ ] Instantiate additional lean-coder case specifications and real-work holdouts as needed.
- [ ] Optional: merge author-chapter voice.md/structure.md into SKILL.md if trials show they are rarely loaded or redundant.
- [ ] Optional: user may ask to remove unmanaged destination skills (databricks-*, find-skills); delete only named folders.
