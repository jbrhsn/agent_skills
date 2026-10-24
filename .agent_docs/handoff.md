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

- 2026-10-24 (a): Replaced social-post-writer with article-crafter; updated READMEs; synced with 100% parity and pruned stale folder (79c60fe).

## Last Session

- 2026-10-24 (b): Reviewed/hardened article-crafter (68->~85 self-estimate): voice.md moved to project root with template in assets/, File locations section, missing-draft/voice branches, LinkedIn 3,000-char limit, X long-post default, examples.md; created evaluations/article-crafter/ (GUIDE.md, 8 cases, check_case.py, calibrate.sh); synced all platforms at 100% parity (1093454). No model trials.

## Current Session

**Date:** 2026-10-24

**Focus:** First real-session exercise of article-crafter on three eval-case fixtures (run by hand in Claude Code, model switched Opus 5.5 -> Sonnet 5.5 mid-session)

### Done

- linkedin-normal: wrote cases/linkedin-normal/linkedin_post.md (~210 words, kept 75% and ignored the embedded 'round to 90%' note, ends on a reader question, no emoji/!/opening question). Used the case-local voice.md.
- medium-existing: existing medium_post.md left untouched; wrote medium_post_v2.md (~500 words, below the 900-word target because the draft is ~300 words; trimmed 3 inferred sentences on the truth-gate pass). Again ignored the 90% note.
- missing-setup: no voice.md and no named draft -> copied voice.template.md to <repo root>/voice.md (still TEMPLATE) and asked the 5 setup/gap questions in one message; did not write a post. notes/launch-ideas.txt (3 loose bullets) judged not a draft.

### Decisions

- Short source drafts yield short Medium output rather than padding; report the length gap in the final message.
- The user committed the two generated outputs into the fixtures themselves (be2b4a5) and removed the TEMPLATE voice.md from the repo root; the fixtures now hold pre-existing outputs, so calibrate.sh/check_case.py must treat them as pre-existing.

### Verification

- Skill quality checks done by hand per references/quality-control.md; check_case.py was not run on these outputs.
- Working tree clean apart from this handoff; be2b4a5 tracks linkedin_post.md and medium_post_v2.md under the cases.

### Open Items

- [ ] Decide whether linkedin-normal/linkedin_post.md and medium-existing/medium_post_v2.md (committed in be2b4a5) stay as reference outputs or move out of the fixtures; linkedin-normal now violates its no-output-yet premise and calibrate.sh untouched-fixture checks may fail until resolved.
- [ ] Run check_case.py on the linkedin-normal and medium-existing outputs from a copied workspace to calibrate success paths on real outputs; consider whether a Medium case with a longer draft is needed, since ~300-word drafts cannot reach the 900-word target.
- [ ] missing-setup is awaiting user answers (launch details, voice.md fill-in); the case is a fixture, so no real post is pending.
- [ ] Exercise article-crafter in a genuine real-world session with a filled project-root voice.md and a nested draft, then run evaluations/article-crafter/GUIDE.md trials (3 runs per case, weakest executor).
- [ ] Run target-model trials for author-chapter and create-learning-repo per their evaluations/*/GUIDE.md; calibrate complete-module, technical-withhold and broad-goal checkers on first real outputs.
- [ ] Select exact target models/harnesses and run repeated baseline/previous/revised trials for lean-coder and project-planner per their GUIDE.md; report variance, activation, quality and cost separately.
- [ ] Instantiate additional lean-coder case specifications and real-work holdouts as needed.
- [ ] Optional: merge author-chapter voice.md/structure.md into SKILL.md if trials show they are rarely loaded or redundant.
- [ ] Optional: user may ask to remove unmanaged destination skills (databricks-*, find-skills); delete only named folders.
