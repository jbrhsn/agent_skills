# Project Handoff

<!-- Managed by the end-session / init-session skills. Section order is fixed; the file is compacted on every write, not appended to. -->

## Project Snapshot

agent_skills distributes 5 canonical skills under skills/ (agent_session_management: init-session, end-session; content_creation: article-crafter; learning: author-chapter, create-learning-repo), 3 base agents under agents/, and the opt-in OpenCode search-internet plugin under plugins/. Targets: OpenCode, IBM Bob, Antigravity, Claude Code, Codex/ChatGPT. Authoritative instructions: AGENTS.md and WRITING_GUIDE.md; public details: root/category READMEs and scripts/README.md. Edit canonical sources, then sync outward (uv run scripts/sync_all.py --dry-run, then --verify). Maintainer evaluations live in evaluations/{lean-coder,project-planner,author-chapter,create-learning-repo,article-crafter}/ (GUIDE.md, cases/, check_case.py, calibration scripts); they are never synced. Run Python through uv run using the target project's .venv; sync scripts and test suites run cleanly across Python 3.9+. The handoff is already tracked although .agent_docs/ is ignored; newly generated archives remain local.

## Cumulative Learnings

- Use WRITING_GUIDE.md when writing or reviewing skills. User prioritizes weaker executors: explicit inputs, ordered actions, decision criteria, completion evidence, examples, bounded recovery and target-model regression evaluation. Match specificity to actual risk; do not impose arbitrary architectures, approvals, quotas or documents. Reference files over 100 lines need a contents line.
- Skill review pattern the user accepts: rate /100 with a criteria table, list issues most-important-first with file:line evidence, distinguish observed (ran it) from untested concerns, then apply fixes on request. Common defects found: hedge-heavy 'use judgment' prose, no numbered steps/done-conditions, rules duplicated across references, reference files >100 lines without contents, no failure/out-of-scope example, hard-wrapped Markdown, contradictory numeric limits.
- Keep runtime context selective. Combine small files only when they serve the same concern; otherwise retain separation. Define each rule once (e.g. author-chapter's default audience and 80/20 rule live only in its SKILL.md; references point back).
- Keep Markdown unwrapped. Edit this repository's sources rather than synced configuration copies. Skill sync flattens category paths; generated agent references use skill names. Shared destination folders must never be wiped wholesale.
- Sync replaces each owned skill folder wholesale (rmtree + copytree in scripts/common.py), so user-edited files must never live inside a skill folder; keep them in the user's project (article-crafter's voice.md lives at the project root, the skill ships only assets/voice.template.md). sync_all.py --skills a,b --verify updates only named skills but still re-syncs agents and plugins; omitting --plugins uninstalls installed OpenCode plugins, so check ~/.config/opencode/plugin/.agent_skills_manifest.json first (empty files list as of 2026-10-24). Full skill sync prunes only folders listed in .agent_skills_skills_manifest.json.
- Destinations also hold skills this repo does not manage (verified 2026-10-24): 7 databricks-* skills in OpenCode and Claude Code, Claude Code's own synced/ and .trash/, and find-skills in ~/.agents/skills. Bob and Antigravity hold only the 5 repo skills. Never remove unmanaged folders without explicit per-folder user instruction.
- All interpreter programs are saved under the target .temp/ before execution; maintained helpers may then be promoted (e.g. evaluations/article-crafter/calibrate.sh). Python uses uv run --python PROJECT/.venv/bin/python python SCRIPT.py; never bare python3.
- create-learning-repo helper scaffold.py: prefer plan.json (YAML coerces NULL/yes/no/on/off/3.10). Modes: default skips existing files; --update creates new chapters, regenerates README.md/PLAN.md, merges progress.md, refreshes nav and lists files with edited footers as 'needs manual update'; --force overwrites learner work; --update and --force are exclusive; no mode deletes files.
- Maintainer evaluation stays outside installed skills under evaluations/{skill}/. Pattern: cases/<case>/REQUEST.md (executor sees only the User request) plus starting files; GUIDE.md rubric of acceptance and rejecting failures; check_case.py <case> <workspace> for objective checks; trial protocol shared by linking project-planner/GUIDE.md#trial-protocol. Calibrate checkers on untouched fixtures, simulated correct runs, and simulated wrong runs (calibration has caught real checker bugs). Structural checks, calibration and actual model trials prove different things; no smaller-model quality, activation, cost or latency improvement has been measured for any skill.
- article-crafter contract (user decisions 2026-10-24): source draft = file the user names, else draft.md at project root; if none, ask which file or ask the user to write an initial draft. voice.md is always read/created at project root (Git root, else cwd); missing -> copy template there and ask; title containing TEMPLATE -> unfilled, ask. Audience/goal asked only when missing, always with top 3 draft-based suggestions plus Other. Setup questions from steps 1-5 go in one message. Every written file (output, _v2/_v3, notes.md) goes in the draft folder, however nested. X default is the Premium long post; article or short post (<=280 chars) only on explicit request, never ask. Shareability is a quality check, not a hard gate. Out of scope: other platforms, proofreading.
- article-crafter references keep durable writing craft from user-supplied research and drop distribution tactics (posting times/frequency, pods, reply routines, mutuals, profile, measurement, payout figures, exact algorithm weights). Research docs are not stored in the skill.
- Platform facts (web-checked or user research, 2026-10-24): LinkedIn posts cap at 3,000 characters, Premium does not raise it; 'see more' fold about 140 chars mobile / 210 desktop. X Premium long posts allow 25,000 characters; ~280 chars show before 'Show more'. X ranks by predicted per-viewer actions: shares (copy link/DM), replies, quotes, follows >> likes; negatives (report/mute/block) are heavy; posts leave For You after ~48h; X says links are not penalised (since mid-2025); X does not render Markdown in posts.
- Research requests may explicitly authorize subagents; keep direct official links beside conditional rules; honor installed versions, existing contracts and authorization instead of prescribing upgrades or migrations.
- end-session retains whole-project memory plus current and two prior sessions; rotate once per distinct session and use --checkpoint for repeats. Archive prior memory, commit eligible tracked work locally, preserve unrelated staging, skip empty commits, never force-add ignored archives or push/amend without authorization.
- Sync script compatibility: scripts/common.py and scripts/sync_claude_agents.py require from __future__ import annotations to support PEP 604 union types on Python 3.9.

## Previous Session

- 2026-10-24 (c): Exercised article-crafter on linkedin-normal, medium-existing, missing-setup fixtures by hand in Claude Code; short drafts give short Medium output (not padded); outputs committed into fixtures (be2b4a5). No check_case.py run.

## Last Session

- 2026-10-24 (d): article-crafter audience/goal step 4 (top 3 suggestions + Other, only when missing), core-principles/quality-control rewrite, LinkedIn and Medium references rewritten from user research (44baad2, ed3ee86); new audience-missing eval case; dry-run only, synced in session (e).

## Current Session

**Date:** 2026-10-24

**Focus:** article-crafter: X reference rework from user-supplied Oct 2026 X research

### Done

- references/x.md rewritten (b77d8e6): ranking rationale without weights, optimisation order (forwardable, substantive-reply room, reason to follow, no negatives), first-line rules (true specific as full sentence; no bare number, lowercase, question, hook formula), short-post anatomy + 6 shapes table, long-post anatomy (first ~280 chars standalone, 1,200-3,500 chars, turn, screenshot close, 4 types), plain text only (no **, #, [](); articles keep ##), link rule corrected to 'allowed, no teasers', tone (awe/amusement/useful anxiety, no dunking), bait + AI-cadence bans, pre-save checklist, contents line.
- examples.md and evaluations GUIDE.md X rows updated to the new length/rules; check_case.py adds x_post_checks (no Markdown, no bait phrase, no hashtags) to x-long and x-short; calibrate.sh adds good-xl/bad-xl.
- uv run scripts/sync_all.py --verify run: 100% parity on all 5 platforms, Antigravity agents and Claude subagents; delivered the audience/Medium changes too.

### Decisions

- Kept the long-post X default (prior user contract) although the research recommends short as default; asked the user, no answer yet.
- Dropped from research on purpose: posting frequency, reply routine, mutuals, profile, under_the_hood, measurement, exact weights, cold-start mechanics, sample dissections.

### Verification

- calibrate.sh: good-xl passes all checks; bad-xl fails exactly Markdown, bait-phrase, hashtag checks; good-li/xs/ms/nd still pass. No model-run trials.
- sync_all.py --dry-run then --verify: no errors, 100% parity.

### Open Items

- [ ] User to decide: keep X default as long post or switch to short post (research recommends short default).
- [ ] Exercise the new X, Medium and audience/goal behaviour in a real session; run GUIDE.md trials (3 runs per case, weakest executor).
- [ ] Calibration drift: linkedin-normal and medium-existing pass untouched and bad-md fails 1 check (not 5) because fixtures hold committed outputs; move outputs out or fix calibrate.sh header/expectations. Consider a longer Medium draft case.
- [ ] Run target-model trials for author-chapter, create-learning-repo, lean-coder, project-planner per their evaluations/*/GUIDE.md.
- [ ] Optional: merge author-chapter voice.md/structure.md into SKILL.md if rarely loaded; user may ask to remove unmanaged destination skills (databricks-*, find-skills), only named folders.
