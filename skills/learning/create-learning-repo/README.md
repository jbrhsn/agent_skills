# Create Learning Repo

<p align="center">
  <img src="../../../assets/readme/hero-create-learning-repo.svg" alt="A learning goal, turned into a route: chapters, a roadmap and progress tracking" width="100%">
</p>

Designs or reviews a learning path, organizes a syllabus, or creates a repository with chapter briefs and progress tracking. A plan request produces a plan; a repository request goes straight to file creation unless the user asks to review the plan first.

## Approach

`SKILL.md` routes the request to a deliverable (plan, review, improved plan, repository, or repository plus content), then builds the smallest path to the goal. Chapters are capabilities in prerequisite order, each with a depth boundary and an observable completion check, and the plan states how to demonstrate the overall goal. Effort is checked against any time budget. A broad, exploratory goal is enough to begin.

## Bundled helper

<p align="center">
  <img src="../../../assets/readme/diagram-create-learning-repo.svg" alt="Goal, plan.json, scaffold.py, repository" width="100%">
</p>

`scripts/scaffold.py` turns `plan.json` (preferred) or `plan.yaml` into sections → modules → chapters, plus `README.md`, a linked `PLAN.md` roadmap, and `progress.md`. It runs with `uv run`. It rejects invalid plans and dependency order with field-level errors, and warns about missing depth or completion checks.

| Mode | Behaviour |
|---|---|
| default | Creates missing files; skips existing ones |
| `--dry-run` | Prints what would happen; writes nothing |
| `--update` | For a changed plan: creates new chapters, regenerates `README.md` and `PLAN.md`, merges `progress.md` keeping learner status, and refreshes navigation. Lists files whose generated markers were edited. |
| `--force` | Overwrites every file, including learner work |

No mode deletes files. `PLAN.md` is generated, so edit the plan file and rerun with `--update` instead of editing `PLAN.md` by hand. A successful run doesn't prove the plan is educationally complete; the agent still reviews coverage, scope, and effort.

## External dependencies

With `plan.json`, the default, nothing is downloaded. Only a `plan.yaml` needs one package, PyYAML from PyPI, and the agent tells you first. It goes into `assets/tools/cache/` at the root of the project you run it from, and `uv` puts a `.gitignore` in that folder so it stays out of Git. Delete the folder at any time; it is fetched again when needed.

The helper needs [`uv`](https://docs.astral.sh/uv/) on your computer. Without it, the agent creates the files directly.

## References

| Reference | Use |
|---|---|
| [Examples](references/examples.md) | Representative requests: normal, plan change, review only, out of scope |
| [Interview](references/interview.md) | Optional questions for missing context |
| [Gap analysis](references/gap-analysis.md) | Reviewing an existing plan |
| [Research](references/research.md) | Verifying expectations and improving depth notes |
| [Profiles](references/profiles.md) | Helper presets and custom tiers |
| [Plan schema](references/plan-schema.md) | Required input fields and optional metadata |
| [Templates](references/templates.md) | Standard helper output |
| [Bash fallback](references/bash-fallback.md) | Shell creation when useful |
