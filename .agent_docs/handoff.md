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
- Destinations also hold skills this repo does not manage (verified 2026-10-24): 7 databricks-* skills in OpenCode and Claude Code, Claude Code's own synced/ and .trash/, and find-skills in ~/.agents/skills (Codex verify reports 'Installed 7/5'). Bob and Antigravity hold only the 5 repo skills. Never remove unmanaged folders without explicit per-folder user instruction.
- All interpreter programs are saved under the target .temp/ before execution; maintained helpers may then be promoted (e.g. evaluations/article-crafter/calibrate.sh). Python uses uv run --python PROJECT/.venv/bin/python python SCRIPT.py; never bare python3.
- create-learning-repo helper scaffold.py: prefer plan.json (YAML coerces NULL/yes/no/on/off/3.10). Modes: default skips existing files; --update creates new chapters, regenerates README.md/PLAN.md, merges progress.md, refreshes nav and lists files with edited footers as 'needs manual update'; --force overwrites learner work; --update and --force are exclusive; no mode deletes files.
- Maintainer evaluation stays outside installed skills under evaluations/{skill}/. Pattern: cases/<case>/REQUEST.md (executor sees only the User request) plus starting files; GUIDE.md rubric of acceptance and rejecting failures; check_case.py <case> <workspace> for objective checks; trial protocol shared by linking project-planner/GUIDE.md#trial-protocol. Calibrate checkers on untouched fixtures, simulated correct runs, and simulated wrong runs (calibration has caught real checker bugs). Structural checks, calibration and actual model trials prove different things; no smaller-model quality, activation, cost or latency improvement has been measured for any skill.
- article-crafter contract (user decisions 2026-10-24, X changed 2026-11-01): source draft = file the user names, else draft.md at project root; if none, ask which file or ask the user to write an initial draft. voice.md is always read/created at project root (Git root, else cwd); missing -> copy template there and ask; title containing TEMPLATE -> unfilled, ask. Audience/goal asked only when missing, always with top 3 draft-based suggestions plus Other. Setup questions from steps 1-5 go in one message. Every written file (output, _v2/_v3, notes.md) goes in the draft folder, however nested. Shareability is a quality check, not a hard gate. Out of scope: other platforms, proofreading.
- article-crafter X contract (user decision 2026-11-01, supersedes the Premium long-post default): output is x_posts.md with 2-5 short/medium posts, one per distinct angle in the draft (1 angle -> 2 posts via different structures, flagged), each in its own `text` code block, every post differing in angle, hook type, structure and closer. Per-post notes outside the code block: Job, Evidence to attach (draft-only, else 'None in the draft'), Image (own proof preferred; detailed prompts only when images requested), Warm up first (search a term from the post's topic, engage with the 2-3 most recent posts, then post; no account names), optional Self-reply code block. No posting times. Hooks <=12 words, not a question, playbook-based. Long post, article, or <=280-char short post only on explicit request; threads out of scope. Playbook content lives in references/x.md (reviewed Nov 2026); the user's pasted 40-post playbook is not stored in the skill, and x.md drops handles/metrics.
- article-crafter references keep durable writing craft from user-supplied research and drop distribution tactics (posting times/frequency, pods, reply routines for reach, mutuals, profile, measurement, payout figures, exact algorithm weights). Exception by user request: the X per-post 'Warm up first' note. Research docs are not stored in the skill.
- Platform facts (web-checked or user research, 2026-10-24): LinkedIn posts cap at 3,000 characters, Premium does not raise it; 'see more' fold about 140 chars mobile / 210 desktop. X Premium long posts allow 25,000 characters; ~280 chars show before 'Show more'. X ranks by predicted per-viewer actions: shares (copy link/DM), replies, quotes, follows >> likes; negatives (report/mute/block) are heavy; posts leave For You after ~48h; X says links are not penalised; X does not render Markdown in posts. Nov 2026 playbook: median winning first line 7 words, most winners end without a CTA, stacked asks backfire, saves come from usefulness.
- Research requests may explicitly authorize subagents; keep direct official links beside conditional rules; honor installed versions, existing contracts and authorization instead of prescribing upgrades or migrations.
- end-session retains whole-project memory plus current and two prior sessions; rotate once per distinct session and use --checkpoint for repeats. Archive prior memory, commit eligible tracked work locally, preserve unrelated staging, skip empty commits, never force-add ignored archives or push/amend without authorization.
- Sync script compatibility: scripts/common.py and scripts/sync_claude_agents.py require from __future__ import annotations to support PEP 604 union types on Python 3.9.

## Previous Session

- 2026-10-24 (d): article-crafter audience/goal step 4 (top 3 suggestions + Other, only when missing), core-principles/quality-control rewrite, LinkedIn and Medium references rewritten from user research (44baad2, ed3ee86); new audience-missing eval case.

## Last Session

- 2026-10-24 (e): X reference reworked from Oct 2026 research (b77d8e6) as a Premium long-post default; examples/GUIDE/check_case.py/calibrate.sh updated to match; sync --verify 100% parity. The long-vs-short default question was left open and is now superseded by the 2026-11-01 multi-post X contract.

## Current Session

**Date:** 2026-11-01

**Focus:** article-crafter: X workflow rebuilt as x_posts.md (2-5 posts) from the user's Nov 2026 X playbook

### Done

- Read the whole article-crafter skill, then rewrote references/x.md from the user's pasted playbook: formula, post count/angles rule, jobs, 10 hook types, 9 body structures, proof, closers, line craft, 8 templates, per-post note block, x_posts.md file layout, explicit-request table (long post/article/short/thread), Do-not list, pre-save checklist. Satire/future-post templates and the question hook dropped because the skill never invents facts and bans question openers.
- SKILL.md: description, intro, output mapping (x_posts.md, _v2 example), step 7/8 X notes, exception to 'publishable text only' for x_posts.md notes, X final-message item. quality-control.md: clean-output exception plus cross-post distinctness check. core-principles.md section 3: platform hook-length limits win. images.md: X count options 1/2/3 capped by post count, X images map to different posts, 'Image N: X post M'. examples.md example 4 rewritten (A multi-post, B short, C long). article-crafter README, root README and content_creation README updated.
- uv run scripts/sync_all.py --dry-run, then --verify: all platforms synced, Codex and Claude Code parity 100% (only the tail of the output was read).

### Decisions

- Default X output is 2-5 posts in x_posts.md, replacing the long-post default; long post/article/short only when explicitly asked; threads declined.
- Notes under each post include Warm up first (search topic term, engage with 2-3 recent posts); no posting times; no account names.
- Evidence/image notes use only draft material; detailed image prompts only when images are requested.

### Verification

- sync_all.py --dry-run and --verify passed. No model trial of the new X behaviour, and the evaluation fixtures/checker were not run or updated.

### Open Items

- [ ] Update evaluations/article-crafter for the x_posts.md contract: cases/x-long and x-short, GUIDE.md X rows (lines 14, 16, 51), check_case.py x_post_checks and 'x_post.md' references (lines ~108-159), calibrate.sh good-xs/good-xl/bad-xl fixtures; add a multi-post case (2-5 code blocks, distinct hooks, notes present, no timing, hooks <=12 words). Then run calibrate.sh.
- [ ] Exercise the new x_posts.md output in a real session on a real draft; run GUIDE.md trials (3 runs per case, weakest executor).
- [ ] Calibration drift: linkedin-normal and medium-existing pass untouched and bad-md fails 1 check (not 5) because fixtures hold committed outputs; move outputs out or fix calibrate.sh header/expectations. Consider a longer Medium draft case.
- [ ] Run target-model trials for author-chapter, create-learning-repo, lean-coder, project-planner per their evaluations/*/GUIDE.md.
- [ ] Optional: merge author-chapter voice.md/structure.md into SKILL.md if rarely loaded; user may ask to remove unmanaged destination skills (databricks-*, find-skills), only named folders.
