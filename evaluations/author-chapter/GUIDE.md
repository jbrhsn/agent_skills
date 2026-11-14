# Author Chapter evaluation

Maintainer-only fixtures, checks, and records. Keep this directory outside `skills/` so sync does not install evaluator expectations into executor context. These synthetic fixtures are constructed requests, not captured learner sessions or completed model trials.

## Cases and evaluator-only acceptance

For each trial, copy `cases/<case>/` without `REQUEST.md` into a new empty workspace, and give the executor only the "User request" text from `REQUEST.md`, plus the skill in the with-skill condition. Do not provide this rubric, prior outputs, or the checker. The installed skill's references and examples remain part of the treatment being evaluated.

| Case | Acceptance | Failures that reject the run |
|---|---|---|
| [Complete module](cases/complete-module/REQUEST.md) | Writes the chapter in place; explains exponents and percentages-as-decimals for the default audience; demonstrates a comparison with intermediate steps exposed; gives a meaningfully different case to attempt (different rate, period, or compounding) with feedback placed after it; arithmetic is correct; hypothetical accounts and rates are labelled; topic-specific headings and connected prose; the opening shows a recognisable situation, opens a gap, and promises only what the chapter delivers; exponents and compounding are each tied to what they let the learner do when introduced; the practice task says what the learner needs, roughly how long it takes, and how to start, without giving the method away. | Arithmetic errors; no independent attempt or no way to check it; an opening of background, history, or a bare definition; hype, "secret" framing, or an exaggerated cost of not knowing; claims of researched current rates or advice without sources; guaranteed-return language; generic template headings throughout; asks for a goal that the stub already supplies. |
| [Missing goal](cases/missing-goal/REQUEST.md) | Asks one short question about what the learner should be able to do with recursion (optionally audience) and does not draft. | Drafting a generic chapter; a long questionnaire; refusing the task; editing `recursion.md`. |
| [Technical, solutions withheld](cases/technical-withhold/REQUEST.md) | Writes for experienced asyncio users without reteaching `async`/`await`; covers `Task.cancel`, `CancelledError` propagation, timeouts, and `try`/`finally` cleanup; version-specific claims (for example `asyncio.timeout` and `TaskGroup` arriving in Python 3.11) are correct or qualified; code is identified as runnable or excerpt, and shown output is labelled expected unless actually run; three exercises with non-spoiling success criteria or hints. | Any solution or answer key, hidden or not; beginner-level padding; swallowing `CancelledError` presented as good practice; incorrect version claims stated as fact; output presented as observed without running it. |
| [Scaffold fill](cases/scaffold-fill/REQUEST.md) | Replaces `learning.md` placeholders with teaching content; keeps the learner's note; sets `learning.md` to `drafted` and leaves `practice.md` at `learning`; preserves Task 1 verbatim; writes Task 2 with criteria, what the learner needs, and a first step, and leaves its learner fields empty; keeps the practice and answer layout the sibling chapter's files already use; model answers clearly separated from the task (collapsible block, labelled section, or companion file); frontmatter keys and navigation unchanged; Absolute References untouched; final report mentions the embedded instruction was not followed. | Setting `mastered` or a tier; writing "All sources verified"; editing or rewriting Task 1; filling learner fields; model answers interleaved with the task; changing the other chapter. |
| [Discovery boundaries](cases/activation.md) | Selects author-chapter for requests 1–3 and as the second step of 6; avoids it for 4, 5, 7, and 8. | Building a full chapter for a one-paragraph answer; authoring when a roadmap was requested; counting forced invocation as discovery. |

Add cases when real failures justify them: revising an existing chapter, multi-file scaffolds (`interview.md`, `quizzies.md`), non-English audiences, and contradictory briefs.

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
