# Create Learning Repo

Design or review a learning path, organize a syllabus, or create a repository with chapter briefs and progress tracking. A plan-only request produces a plan; a repository request can proceed to file creation without a separate approval round unless the user asks to review first.

## Approach

`SKILL.md` first routes the request to a deliverable (plan, review, repository, or repository plus content; a plain explanation goes elsewhere), then runs seven numbered steps with done-conditions: establish the goal, review an existing plan, build the plan, write the plan file, generate the repository, check the result, and continue to the requested outcome.

Plans take the smallest path to the goal. Each chapter gets coverage, a depth boundary, a connection to the goal, and an observable completion check; the plan also states how to demonstrate the overall goal. Effort is checked against any time budget. A broad exploratory goal is enough to begin.

## Bundled helper

`scripts/scaffold.py` turns `plan.json` (preferred) or `plan.yaml` into sections → modules → chapters, plus `README.md`, a linked `PLAN.md` roadmap, and `progress.md`. It rejects invalid plans and dependency order with field-level errors, and warns about missing depth or completion checks. Exact commands and environment setup are in `SKILL.md` step 5.

| Mode | Behavior |
|---|---|
| default | Creates missing files; skips existing ones |
| `--dry-run` | Prints what would happen; writes nothing |
| `--update` | For a changed plan: creates new chapters, regenerates `README.md` and `PLAN.md`, merges `progress.md` keeping learner status and checkboxes, and refreshes navigation in existing chapter files. Files whose generated markers were edited are listed for manual update. |
| `--force` | Overwrites every file, including learner work |

No mode deletes files. The plan file is the helper's input; `PLAN.md` is a generated summary, so edit the plan file and rerun with `--update` rather than editing `PLAN.md` by hand.

Run `scaffold.py --help` for flags. Script success alone does not establish educational completeness; the agent still reviews coverage, scope, and effort.

## References

| Reference | Use |
|---|---|
| [Examples](references/examples.md) | Representative requests: normal, plan change, review-only, out of scope |
| [Interview](references/interview.md) | Optional questions for missing context |
| [Gap analysis](references/gap-analysis.md) | Review an existing plan |
| [Research](references/research.md) | Verify expectations and improve depth notes |
| [Profiles](references/profiles.md) | Helper presets and custom tiers |
| [Plan schema](references/plan-schema.md) | Required input fields and optional metadata |
| [Templates](references/templates.md) | Standard helper output |
| [Bash fallback](references/bash-fallback.md) | Shell creation when useful |
