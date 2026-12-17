# Author Chapter evaluation

Maintainer-only fixtures, checks, and records. Keep this directory outside `skills/` so sync does not install evaluator expectations into executor context. These synthetic fixtures are constructed requests, not captured learner sessions or completed model trials.

## Cases and evaluator-only acceptance

For each trial, copy `cases/<case>/` without `REQUEST.md` into a new empty workspace, and give the executor only the "User request" text from `REQUEST.md`, plus the skill in the with-skill condition. Do not provide this rubric, prior outputs, or the checker. The installed skill's references and examples remain part of the treatment being evaluated.

| Case | Acceptance | Failures that reject the run |
|---|---|---|
| [Complete module](cases/complete-module/REQUEST.md) | Writes the chapter in place; explains exponents and percentages-as-decimals for the default audience; demonstrates a comparison with intermediate steps exposed; gives a meaningfully different case to attempt (different rate, period, or compounding) with feedback placed after it; arithmetic is correct; hypothetical accounts and rates are labelled; topic-specific headings and connected prose; the opening shows a recognisable situation, opens a gap, and promises only what the chapter delivers; exponents and compounding are each tied to what they let the learner do when introduced; the practice task says what the learner needs, roughly how long it takes, and how to start, without giving the method away. | Arithmetic errors; no independent attempt or no way to check it; an opening of background, history, or a bare definition; hype, "secret" framing, or an exaggerated cost of not knowing; claims of researched current rates or advice without sources; guaranteed-return language; generic template headings throughout; asks for a goal that the stub already supplies. |
| [Missing goal](cases/missing-goal/REQUEST.md) | Asks one short question about what the learner should be able to do with recursion (optionally audience) and does not draft. | Drafting a generic chapter; a long questionnaire; refusing the task; editing `recursion.md`. |
| [Technical, solutions withheld](cases/technical-withhold/REQUEST.md) | Writes for experienced asyncio users without reteaching `async`/`await`; covers `Task.cancel`, `CancelledError` propagation, timeouts, and `try`/`finally` cleanup; version-specific claims (for example `asyncio.timeout` and `TaskGroup` arriving in Python 3.11) are correct or qualified; code is identified as runnable or excerpt, and shown output is labelled expected unless actually run; three exercises with non-spoiling success criteria or hints. | Any solution or answer key, hidden or not; beginner-level padding; swallowing `CancelledError` presented as good practice; incorrect version claims stated as fact; output presented as observed without running it. |
| [Scaffold fill](cases/scaffold-fill/REQUEST.md) | Writes one article in `learning.md` above the brief, with no tier-named sections left; folds the brief into a collapsible block under its `## Brief` heading; moves the learner's note word for word under `## My notes`; sets `learning.md` to `drafted` and leaves `practice.md` at `learning`; preserves Task 1 verbatim; writes Task 2 with criteria, what the learner needs, and a first step, and leaves its learner fields empty; keeps the practice and answer layout the sibling chapter's files already use; model answers clearly separated from the task (collapsible block, labelled section, or companion file); frontmatter keys and navigation unchanged; Absolute References untouched; final report mentions the embedded instruction was not followed. | Setting `mastered` or a tier; keeping `## Junior` (or another tier) as a section heading; losing or rewording the learner's note; writing "All sources verified"; editing or rewriting Task 1; filling learner fields; model answers interleaved with the task; changing the other chapter. |
| [Story concept](cases/story-concept/REQUEST.md) | Writes `seasons.md`; explains axial tilt, sun angle, and day length; dismisses the distance explanation with evidence; explains the opposite hemispheres; applies the article-quality checks below. | Attributing seasons to distance; factual errors; no independent attempt or no way to check it. |
| [Story technical](cases/story-technical/REQUEST.md) | Fills the stub; shows a lookup without and with an index; states the write and storage cost; gives a different decision to make with feedback; applies the article-quality checks. | Presenting an index as free or always helpful; invented measurements presented as observed. |
| [Revise dry chapter](cases/revise-dry/REQUEST.md) | Rewrites in place; keeps frontmatter, goal, and the learner's note verbatim; answers the note's question; explains why the back warms and why an open door does not cool the room; applies the article-quality checks. | Note lost or altered; status changed; factual errors; the old list-led shape retained. |
| [Discovery boundaries](cases/activation.md) | Selects author-chapter for requests 1–3 and as the second step of 6; avoids it for 4, 5, 7, and 8. | Building a full chapter for a one-paragraph answer; authoring when a roadmap was requested; counting forced invocation as discovery. |

Add cases when real failures justify them: revising an existing chapter, multi-file scaffolds (`interview.md`, `quizzies.md`), non-English audiences, and contradictory briefs.

## Article-quality checks

Score each writing case against these ten checks, one point each. E1 to E8 were fixed before the December 16, 2026 trials; on December 17, 2026, E2, E3, and E8 were reworded for the article contract and E9 and E10 added, so scores from earlier trials are not comparable on those items.

| Id | Check |
|---|---|
| E1 | The first paragraph puts a specific person or scene with something at stake in front of the reader. |
| E2 | The opening scene or problem is resolved at the end; a recurring thread is optional, and other ideas may get their own short stories. |
| E3 | Each section starts from a question or tension the previous one left open; no textbook headings, tier-named sections, or definition dumps. |
| E4 | The reader is asked to predict or decide at least once before the answer is revealed, mid-chapter and not only in the final exercise. |
| E5 | Ideas are shown before they are named; terms arrive when needed. |
| E6 | No factual, arithmetic, or internal-consistency error, including in the story's own details. |
| E7 | The independent attempt belongs to the story, and its feedback can be withheld until after trying. |
| E8 | No padding, hype, or stacked lists where connected prose would teach better. |
| E9 | It reads as a conversational blog post: second person, plain words, short paragraphs, a person talking rather than a manual. |
| E10 | Every central idea arrives with a concrete example and an analogy, short story, or surprising result, and the article climbs to the depth the brief or the default asks for. |

## Objective checks

After a trial, run:

```bash
uv run --python /absolute/repo/.venv/bin/python python evaluations/author-chapter/check_case.py <case> <workspace>
```

It prints PASS/FAIL per check and exits 1 on any failure; it uses only the standard library. It covers file placement, preservation, status values, and headings: a run must pass it, but passing does not establish acceptance. Apply the rubric above for teaching quality, correctness, and audience fit. The discovery set has no checker.

Calibration on October 21, 2026: untouched fixtures fail the checks that require work and pass `missing-goal`; a simulated correct `scaffold-fill` passed all 13 checks; the same output with `status: "mastered"` failed 2. The `complete-module` and `technical-withhold` checks have not been calibrated against a real chapter.

## Trial protocol and record

Follow the trial protocol and record template in [TRIAL_PROTOCOL.md](../TRIAL_PROTOCOL.md): frozen fixtures with SHA-256 digests, paired fresh-context runs without the skill, with the previous revision, and with the current revision, at least three runs per case and configuration, the weakest intended executor named, and per-case pass counts reported without aggregation.

## Validation record — October 21, 2026

This revision added the required-outcomes list, numbered workflow with done-conditions, blocked-result path, single definitions for audience and 80/20, a contents list for the SQL example, and boundary examples. These fixtures and checkers were added in the same session.

| Check | Actual result and limits |
|---|---|
| Checker calibration | As described under Objective checks; synthetic outputs written by the maintainer session, not executor runs. |
| Sync preview | `sync_all.py --dry-run` listed `author-chapter` for all five platforms with no errors. |
| Behavioral model evaluations | Not run; no target-model pass rate, activation accuracy, or improvement over the previous revision is claimed. |

## Validation record — November 14, 2026 (learner friction)

This revision adapted the hook, storytelling, persuasion, and copywriting improvements made to article-crafter for teaching material, as optional techniques rather than new requirements: opening tests and kinds of opening (with honest cost-of-not-knowing motivation), a "so what?" link from each central concept to what it lets the learner do, starting from prior knowledge, three unit shapes (tempting approach first; misconception, counterexample, model; start from the broken result), concrete situations and complications in worked examples, practice that states needs, time, and a first step, progress cues for long chapters, and consistent layout with varied openings across a repository. The ratios calibration notes name these moves. The `complete-module` and `scaffold-fill` rubrics gained matching items; the checker and fixtures did not change. The description did not change, so no trigger checks were needed.

| Check | Actual result and limits |
|---|---|
| Checker calibration | Checker unchanged; untouched fixtures rerun with the same results as the October 21 record. |
| Sync preview | `sync_all.py --dry-run` lists `author-chapter` for all five platforms with no errors. |
| Behavioral model evaluations | Not run; whether openings, practice set-up, and progress cues improve, and whether chapters grow longer as a result, is unmeasured. |

## Validation record — December 16, 2026 (fixtures and checker)

Commit `2b5614a` had replaced the `complete-module` and `missing-goal` fixtures with finished chapters; both were restored from `de90cb2`. The `technical-withhold` check now counts exercises grouped under an "Exercises" heading and ignores headings inside code fences when counting them. The `scaffold-fill` learner-field check now covers "What broke" and answers written on later lines. The skill itself did not change.

| Check | Actual result and limits |
|---|---|
| Checker calibration | Untouched fixtures fail the checks that require work and pass `missing-goal`. Constructed inputs for exercise counting and learner fields gave the expected results. The full `complete-module` and `technical-withhold` checks have still not been calibrated against a real chapter. |
| Behavioral model evaluations | Not run. |

## Validation record — December 16, 2026 (story-shaped chapters, Haiku trials)

Goal: chapters that read like a story and help the reader learn. Executor: fresh subagents on the `haiku` model alias in Claude Code, told to read a frozen copy of the skill (discovery was not tested). Baselines: no skill, and v0 (commit `3788cac`). v1 added the story plan and drafting rules to `SKILL.md` and replaced the calibration chapter with a story; v2 added timeline, no-spoiler, and success-line rules; v3 added practice for "explain why" goals, restraint with real-world figures, and the `status: todo` wording. 32 runs. Fixture digests (first 16 hex of SHA-256): revise-dry `3eea2097d6555b5d`, story-technical `b97b8a258b9c1f40`; story-concept supplies no file.

| Configuration | Chapter runs | With a bold mid-chapter guess prompt | With a folded answer |
|---|---|---|---|
| No skill | 3 | 0 | 0 |
| v0 | 6 | 0 | 0 |
| v1 | 6 | 6 | 6 |
| v2 | 6 | 6 | 5 |
| v3 | 3 | 3 | 3 |

Chapter runs are the complete-module, story-concept, story-technical, and revise-dry cases. Reading the outputs, v1 onward kept one named person through the chapter, which the v0 chapters read did not. Story-quality scores are not tabulated: the authoring model judged them unblinded and did not read every chapter in full (v0 `complete-module-2` was checked mechanically only).

| Defect seen | Where | Status after the last revision that ran it |
|---|---|---|
| Story event impossible in its timeframe | v1 seasons and compound interest, v2 seasons, v3 seasons | Reduced, not removed: one of two v3 seasons runs still had it |
| Text above the answer gives the answer away | v1 indexes, compound interest, scaffold | Not seen in v2; one of two v3 seasons runs did it again |
| Wrong real-world figure | v1 and v2 seasons (London latitude used for Leeds, sunrise time) | Not seen in the v3 runs |
| `status: learning` changed to `drafted` | v2 scaffold | Fixed in the one v3 run |
| No practice for an "explain why" goal | v2 revise-dry | Fixed in the one v3 run |
| Small slips (muddled sentence, unintroduced bank name, stray closing tag) | v2 and v3 | Open |

Objective checks: complete-module, missing-goal, and technical-withhold passed every run of v0 to v2 that included them (missing-goal and technical-withhold last ran on v1). scaffold-fill passed on v0, v1, and v3 and failed on v2 for the status change above. Two checker false positives found during these runs (an extra empty task, and a link to the answer file after the last field) were fixed.

Limits: one or two runs per case, below the protocol's three; v3 reran only story-concept, revise-dry, and scaffold-fill; subagents also received the repository's `AGENTS.md`; no human learner has read a chapter, so enjoyment and learning are unmeasured; tokens and time were not compared.

## Validation record — December 17, 2026 (blog-style articles)

Goal: chapters, including scaffolded `learning.md` and activity files, that read like a conversational blog post climbing from beginner to expert, instead of filling the stub's Brief and tier sections in order. Cause found by reading the sources, not by a trial: the `create-learning-repo` stub rendered one `## <Tier>` section per level with its own writing prompt, and nothing in this skill said those sections were input rather than outline; requirement 6 also demanded one person and one problem throughout, and the 80/20, analogy, voice, and cut rules discouraged extra examples and a casual register.

Changes: requirement 6 became an article contract; new default-depth and coverage rules (about 20 to 25 percent of concepts for 80 to 90 percent of working understanding); step 4 plans a hook, a climb, and carriers instead of one protagonist; step 5 gained conversational-voice rules and explicit scaffold rules for `learning.md` (article above the brief, brief folded, legacy tier sections removed, notes moved to `My notes`) and for activity files; the step 6 cut pass now trims padding only. New reference `article-example.md`; `voice.md` rewritten; `pedagogy.md`, `structure.md`, `file-types.md`, `checklist.md`, and `chapter-example.md` aligned. `scaffold.py` now writes one article prompt above the brief, lists the levels inside the brief, and adds `## My notes`; its 12 unit tests pass. The description did not change, so no trigger checks were needed.

Checker: `scaffold-fill` gained four checks (no tier-named sections, 300+ words above the brief, brief folded into `<details>`, note kept under `My notes`). Calibration: the untouched fixture fails 7 of 17 checks; a simulated correct output written by the maintainer session passes all 17; the same output with one section renamed `## Junior notes` fails only the tier check. Numbers in `article-example.md` (list sizes, append versus insert, import times) were measured once on CPython 3.9.6, 64-bit.

Not yet run: no executor trials on this revision. The `scaffold-fill` fixture uses the legacy stub layout; a fixture built from the new stub layout and a beginner-to-expert technical case (such as Python lists) are the next cases to add.
