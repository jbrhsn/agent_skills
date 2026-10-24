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

- 2026-10-24 (b): Hardened article-crafter (voice.md at project root, File locations, X long default, examples.md), created evaluations/article-crafter/ (GUIDE.md, cases, check_case.py, calibrate.sh); synced at 100% parity (1093454).

## Last Session

- 2026-10-24 (c): Exercised article-crafter on linkedin-normal, medium-existing, missing-setup fixtures by hand in Claude Code; short drafts give short Medium output (not padded); outputs committed into fixtures (be2b4a5). No check_case.py run.

## Current Session

**Date:** 2026-10-24

**Focus:** article-crafter: audience/goal question, LinkedIn then Medium reference upgrades from user-supplied research

### Done

- SKILL.md: new step 4 Audience and goal (asks only when missing; top 3 suggestions built from the draft, recommended first, plus Other); gap check is step 5; steps 1-5 batched in one message; non-interactive: step 4-5 questions go to notes.md. Final message flags voice.md expertise mismatch and Medium-only items.
- core-principles.md rewritten (audience/goal, hook = specific claim not question, structure by goal, story rules, share-trigger table, no-bait ending, early credibility + promise match); quality-control.md now 3 gates + 11 checks (audience fit, tension, specifics).
- linkedin.md rewritten (150-250 words, hook inside preview, 1-3 sentence paragraphs, links only when click is the goal, 0-3 hashtags, checklist). LinkedIn articles/newsletters out of scope.
- medium.md rewritten from the Oct 2026 playbook: one game per piece (search/Boost/share), length follows promise, headline formula + banned formulas, subtitle <=15 words, first-150-words (claim, why me, what you get), genre-based body, ending, no friend link, checklist, and final-message-only publish settings/visual suggestion. Payout figures deliberately omitted (change often).
- examples.md (5 runs incl. audience missing), README, evaluations: new cases/audience-missing, check_audience_missing, GUIDE row, calibrate.sh entry; solid fixture drafts now name an audience.
- Dropped from research on purpose: posting times, pods, carousels, post-publish measurement, 'AI only to proofread', sample dissections.

### Decisions

- User: research docs are not stored in the skill; goal question allowed but always with top 3 suggestions; Medium research supplied later (now applied).
- Medium reference keeps durable craft rules, not Partner Program payout mechanics.

### Verification

- uv run scripts/sync_all.py --dry-run lists article-crafter for all 5 platforms, no errors (after Medium edit too).
- calibrate.sh: audience-missing/thin-draft/unfilled-voice pass untouched; simulated good outputs pass, bad LinkedIn output fails named checks. No model-run trials. Medium fixture checks unchanged (format unchanged).

### Open Items

- [ ] Run uv run scripts/sync_all.py --verify to push the updated article-crafter to destinations (not yet synced after 44baad2 and the Medium commit).
- [ ] Exercise the new audience/goal flow and the Medium reference in a real session; run GUIDE.md trials (3 runs per case, weakest executor).
- [ ] calibrate.sh header says output cases should fail untouched, but linkedin-normal and medium-existing pass untouched because fixtures hold outputs; resolve (move outputs out or fix header/expectation). Consider a longer Medium draft case.
- [ ] Run target-model trials for author-chapter, create-learning-repo, lean-coder, project-planner per their evaluations/*/GUIDE.md.
- [ ] Optional: merge author-chapter voice.md/structure.md into SKILL.md if rarely loaded; user may ask to remove unmanaged destination skills (databricks-*, find-skills), only named folders.
