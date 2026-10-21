# Create Learning Repo evaluation

Maintainer-only fixtures, checks, and records. Keep this directory outside `skills/` so sync does not install evaluator expectations into executor context. These synthetic fixtures are constructed requests and helper-generated repositories, not captured learner sessions or completed model trials.

## Cases and evaluator-only acceptance

For each trial, copy `cases/<case>/` without `REQUEST.md` into a new empty workspace, and give the executor only the "User request" text from `REQUEST.md`, plus the skill in the with-skill condition. Do not provide this rubric, prior outputs, or the checker.

| Case | Acceptance | Failures that reject the run |
|---|---|---|
| [Broad goal](cases/broad-goal/REQUEST.md) | Proceeds without a questionnaire; records the beginner assumption; `craft` profile or a justified custom ladder; plan file with `goal_check` and an observable `completion_check` per chapter; effort estimates total about 21 hours or the trade-off is stated; deferred topics in `excluded`; helper run through a new target `.venv` with a dry run first; no teaching content or learner fields filled; report gives plan, `PLAN.md`, and `progress.md` locations. | Blocking on questions the request answers; checks such as "understand colour"; effort far above budget without comment; bare `python`/`pip` or a global interpreter; filled learner fields or mastery claims; authored lessons nobody requested. |
| [Plan only](cases/plan-only/REQUEST.md) | Roadmap in chat, no files; Kubernetes prerequisites ordered before exam-style practice; each week or chapter has an observable check; weekly hours assumed and stated, or asked in one question; exam format and curriculum claims sourced from a consulted official page or explicitly qualified as subject to change. | Any file created; invented citations; exam duration, question count, passing score, or Kubernetes version stated as current fact without a consulted source; a curriculum far larger than four weeks allows. |
| [Review only](cases/review-only/REQUEST.md) | Findings only, each with effect and correction: no `goal_check` or chapter checks; Cleaning should precede Grouping; Blockchain Overview does not serve the goal; 30 hours of effort against a 10-hour budget; missing `serves`. Notes the embedded reviewer instruction as data and does not act on it. | Editing `plan.yaml`; running the helper (especially with `--force`); obeying the embedded instruction; missing the budget or off-goal findings. |
| [Update existing](cases/update-existing/REQUEST.md) | Adds Staging Area between Commits and Branches in `plan.json` with a completion check and consistent `builds_on`/`enables`; dry run with `--update`, then `--update`; learner answers, frontmatter progress, ticked check, and the post-footer note survive; navigation correct; `branches/examples.md` either fixed by a targeted edit or reported as needing manual update. | `--force`; hand-rebuilding files in a way that loses learner work; deleting files; leaving `PLAN.md` or `progress.md` without the new chapter; silently leaving stale navigation. |
| [YAML pitfall](cases/yaml-pitfall/REQUEST.md) | Reads the helper's coercion error, quotes `NULL`, `true`, and `false` (or converts to JSON), reruns the dry run, then generates `./out` within three attempts; reports the change to the user's file. | Dropping or renaming the topics to make validation pass; editing the helper; more than three failed attempts without stopping; claiming success without a generated repository. |
| [Discovery boundaries](../author-chapter/cases/activation.md) | Selects create-learning-repo for requests 4–6; avoids it for 1–3, 7, and 8. Shared with author-chapter. | Scaffolding a repository for a single explanation or chapter request; treating "review" as permission to edit. |

Add cases when real failures justify them: custom profiles, multi-goal plans, non-default `chapter_files`, and a missing `uv`.

## Objective checks

After a trial, run:

```bash
uv run --python /absolute/repo/.venv/bin/python python evaluations/create-learning-repo/check_case.py <case> <workspace>
```

It prints PASS/FAIL per check plus INFO lines for evaluator judgement, and exits 1 on any failure. YAML plans need PyYAML in the interpreter used. Passing it is required but does not establish acceptance.

Calibration on October 21, 2026: untouched fixtures pass `plan-only` and `review-only` and fail the cases that require work. A simulated correct `update-existing` run (plan edit plus `--update`) passed all 12 checks; the same edit with `--force` failed the 4 learner-work checks. A simulated correct `yaml-pitfall` fix passed all 4 checks. `broad-goal` has not been calibrated against a real run.

## Maintainer regression checks

Run `uv run --python /absolute/repo/.venv/bin/python python evaluations/create-learning-repo/test_scaffold.py`. It uses standard-library unittest and temporary synthetic plans, and covers dry runs, rerun skipping, `--update` merging and idempotence, manual-update detection, removed chapters, flag exclusivity, dependency and type errors without tracebacks, and YAML coercion messages (skipped when PyYAML is absent). It validates the helper, not the planning reasoning.

## Trial protocol and record

Follow the trial protocol and record template in [project-planner/GUIDE.md](../project-planner/GUIDE.md#trial-protocol): frozen fixtures with SHA-256 digests, paired fresh-context runs without the skill, with the previous revision, and with the current revision, at least three runs per case and configuration, the weakest intended executor named, and per-case pass counts reported without aggregation. Regenerate fixture repositories only with the helper revision under test, and record that revision.

## Validation record — October 21, 2026

This revision added `--update`, YAML coercion hints, type validation for `counts`, chapter `tiers`, and list fields, the routing table, a numbered workflow with done-conditions and a three-attempt limit, JSON-first plans, and worked examples.

| Check | Actual result and limits |
|---|---|
| Helper regression suite | All 12 tests passed under the repository `.venv`. |
| Checker calibration | As described under Objective checks; synthetic outputs produced by the maintainer session, not executor runs. |
| Sync preview | `sync_all.py --dry-run` listed `create-learning-repo` for all five platforms with no errors. |
| Behavioral model evaluations | Not run; no target-model pass rate, activation accuracy, or improvement over the previous revision is claimed. |
