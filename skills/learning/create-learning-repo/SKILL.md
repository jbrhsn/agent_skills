---
name: create-learning-repo
description: Designs or reviews a learning roadmap, organizes a syllabus, or scaffolds a learning repository with chapter briefs and progress tracking. Use when asked to plan or structure learning, interview preparation, or exam study. Not for writing the chapter content itself or for a plain explanation of a topic.
---

# Create Learning Repo

Turn a learning goal into a path the learner can actually follow: chapters with clear purposes, the right depth, and honest ways to check progress.

## Outcome

Decide the deliverable from the request before anything else:

| Request | Deliverable |
|---|---|
| "Plan / roadmap / syllabus for X" | A plan in chat or a plan file; no repository |
| "Review / critique my plan" | Findings only, each with its effect and a correction; no edits |
| "Improve my plan" | The edited plan, keeping what works |
| "Create / scaffold a learning repo" | A plan file plus the generated repository |
| Repository plus teaching content | The repository, then the chapters (step 7) |
| "Explain X", with no plan wanted | Not this skill: answer directly, or, for a full chapter, check for an available skill that writes teaching material |

A request to create a repository authorizes the routine file creation it implies, so there is no separate approval round unless the user asks to see the plan first. Preserve existing work and explicit scope choices. [examples.md](references/examples.md) shows representative requests and their outcomes.

## What a good plan looks like

- **Chapters are capabilities, not nouns.** "Filter rows and explain how NULL behaves" is a chapter; "WHERE clause" is a topic inside it.
- **It is the smallest path to the goal:** the essential capabilities and their prerequisites, in an order where nothing is used before it is taught. Enrichment is deferred and named, not silently dropped.
- **Every chapter has an observable completion check.** "Given an unfamiliar table, write a filtered query and explain how it treats NULL values" is a check; "understand filtering" is not. The plan also states a `goal_check` for the whole goal.
- **It fits the time the learner has.** Estimate study plus practice per chapter. If the total exceeds the budget, cut or defer the lowest-priority chapters and say so, rather than promising mastery the time can't support.
- **Briefs say what to cover and how deep,** not the lesson itself.

Mediocre moves to avoid: dumping a textbook's table of contents; a chapter for every topic a source mentions; "understand X" completion checks; adding every optional file and the full tier ladder by reflex; replacing the user's direction with a bigger curriculum they didn't ask for; inventing sources.

## Workflow

**1. Establish the goal.** Work out the desired outcome, the starting level, and any constraints (deadline, time budget, required syllabus). A broad, exploratory interest is a valid goal; a job title or deadline isn't required. If the outcome is missing and nothing in the request suggests one, ask one batched question using [interview.md](references/interview.md). Otherwise infer the gaps and record each material assumption in the plan's `assumptions`.

**2. Review an existing plan (only when one is supplied).** Use [gap-analysis.md](references/gap-analysis.md). For a review, report the findings and stop. For an improvement, keep what works and carry the findings into step 3.

**3. Build the plan.** Organize it around capabilities and prerequisites, as described above. Pick a profile from [profiles.md](references/profiles.md). For each chapter, give its coverage, a depth boundary, what it contributes to the goal, and a completion check. Research when currency, exam formats, or role expectations need checking, or when the user asks ([research.md](references/research.md)). Without search access, record the uncertainty as an assumption.

**4. Write the plan file** (for a repository): `plan.json`, following [plan-schema.md](references/plan-schema.md). Prefer JSON, because YAML reads words such as `NULL`, `yes`, and `no` as non-text. Use `plan.yaml` only if the user prefers it, and quote such words. By default each chapter gets three files (`learning`, `examples`, `practice`) and two tiers. Add others only when they serve the goal:

| File | Use |
|---|---|
| `learning.md` | The chapter's explanation (always included) |
| `examples.md` | Worked examples or specimens to study |
| `practice.md` | Tasks, success criteria, and learner reflections |
| `interview.md` | Interview, peer, or examiner questions |
| `thought_leadership.md` | Optional writing angles and supporting evidence |
| `quizzies.md` | Self-assessment and recall |

For a different directory layout, skip the helper: create the files directly from [templates.md](references/templates.md), and keep the links and tracking consistent.

**5. Generate the repository.** `<skill-dir>` is this skill's installed folder. Dry-run first:

```bash
uv run <skill-dir>/scripts/scaffold.py <plan.json> --out <learning-repo> --dry-run
```

Fix any `invalid plan` or `invalid dependencies` errors in the plan file (each one names the field) and rerun. Fill in missing `completion_check` and `goal_check` values; other warnings can stand if they are deliberate. Then run the same command without `--dry-run`.

A JSON plan needs no package. Only a `plan.yaml` needs PyYAML: tell the user, then run from the project root with `uv run --cache-dir assets/tools/cache --with pyyaml <skill-dir>/scripts/scaffold.py ...`. The download then stays in the project's `assets/tools/cache/`, which `uv` keeps out of Git with its own `.gitignore`. Don't install it globally.

For an existing repository whose plan changed, use `--update`. It creates new chapters, regenerates `README.md` and `PLAN.md`, merges `progress.md` (keeping statuses, tiers, and ticked boxes), and refreshes navigation in existing chapter files without touching learner content. Fix files listed under "needs manual update" with targeted edits. **Never use `--force` on a repository that has learner work:** it overwrites everything. No mode deletes chapters removed from the plan, so report those to the user.

If uv isn't available, create the files directly from [templates.md](references/templates.md), or use [bash-fallback.md](references/bash-fallback.md).

**6. Check the result.** A successful script run doesn't prove the plan is complete. Open `PLAN.md`, `progress.md`, and one representative chapter. Check that every requested capability has coverage and a completion check, that prerequisites come first, that exclusions and assumptions appear in `PLAN.md`, and that the effort fits any time budget. Fix defects in the plan file and rerun with `--update`.

**7. Continue and report.** If the request also asks for teaching content, write it now: check whether an available skill writes chapters or tutorials, and give it the path of each stub, whose brief it should follow. If there is none, write the chapters yourself from their briefs, one at a time. Report what was created or changed (with the locations of the plan file, `PLAN.md`, and `progress.md`), material assumptions, exclusions and effort trade-offs, and anything unresolved: remaining warnings, files needing manual updates, orphaned chapter folders, or blocked steps. Include a tree when it helps the user find their way around.
