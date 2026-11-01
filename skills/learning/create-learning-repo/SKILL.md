---
name: create-learning-repo
description: Designs or reviews a learning roadmap, organizes a syllabus, or scaffolds a learning repository with chapter briefs and progress tracking. Use when asked to plan or structure learning, interview preparation, or exam study. Not for writing the chapter content itself (use author-chapter) or for a plain explanation of a topic.
---

# Create Learning Repo

Turn a learning goal into a usable path with clear chapter purposes, appropriate depth, and meaningful ways to assess progress. Deliver a plan, review, or repository according to the request.

## Scope and deliverable

Decide the deliverable from the request before doing anything else:

| Request | Deliverable | Stop after |
|---|---|---|
| “Plan / roadmap / syllabus for X” | A plan in chat or a plan file; no repository | Step 3 |
| “Review / critique my plan” | Findings only; no edits | Step 2 |
| “Improve my plan” | Edited plan, preserving what works | Step 3 |
| “Create / scaffold a learning repo” | Plan file plus generated repository | Step 6 |
| Repository plus teaching content | Repository, then authored chapters | Step 7 |
| “Explain X” with no plan or structure wanted | Not this skill: answer directly or load the `author-chapter` skill | — |

A request to create a repository authorizes routine file creation within that scope; this skill adds no separate approval round. If the user asks to review the plan first, present it at step 3 and wait. Preserve existing work and explicit scope choices. [examples.md](references/examples.md) shows representative requests and outcomes.

## Workflow

### 1. Establish the goal

Identify the desired outcome, starting level, constraints (deadline, time budget, required syllabus), and any supplied plan. A broad interest is a valid goal; a deadline, job title, or detailed interview is not a prerequisite.

- If the outcome is missing and the request gives no direction to infer one, ask one batched question using [interview.md](references/interview.md). Ask only questions whose answers would change the plan.
- Otherwise infer the missing details and record each material assumption in the plan's `assumptions`.

Done when the outcome, starting level, and constraints are known or recorded as assumptions.

### 2. Review an existing plan (only when one is supplied)

Use [gap-analysis.md](references/gap-analysis.md). For a review request, report findings with effect and suggested correction, then stop. For an improvement request, keep the parts that work and carry the findings into step 3. Do not replace the user's direction with a larger curriculum they did not request.

Done when each finding names a concrete gap, its effect on the learner, and a correction.

### 3. Build the plan

Organize topics around capabilities and prerequisites. Choose the smallest path that achieves the goal: include essential capabilities and their prerequisites; defer enrichment unless requested. Pick a profile from [profiles.md](references/profiles.md).

For each chapter, specify coverage, a depth boundary, its contribution to the goal, and one observable completion check. “Given an unfamiliar table, write a filtered query and explain how it treats NULL values” is a completion check; “understand filtering” is not. State a `goal_check` for the overall goal. These are briefs, not lessons or solutions.

With a time budget, estimate study plus practice effort per chapter. If the total exceeds the budget, cut or defer the lowest-priority chapters and record the trade-off; never promise mastery the time cannot support.

Research when currency, exam formats, or role expectations need verification or the user requests it, using [research.md](references/research.md). Without search access, record the uncertainty as an assumption; never invent sources.

Done when every requested capability maps to a chapter and a check, every chapter maps to the goal or a prerequisite, and effort fits any stated budget.

### 4. Write the machine-readable plan

For the standard layout, write `plan.json` following [plan-schema.md](references/plan-schema.md). Prefer JSON: it needs no extra dependency and avoids YAML reading words such as `NULL`, `yes`, or `no` as non-text. Use `plan.yaml` only when the user prefers it, and quote such words.

Choose files, tiers, and counts for the goal. The default is three files per chapter (`learning`, `examples`, `practice`) and two tiers; add others only when they serve the goal:

| File | Intended use |
|---|---|
| `learning.md` | Explanation of chapter topics (always included) |
| `examples.md` | Worked examples or specimens to study |
| `practice.md` | Tasks, success criteria, and learner reflections |
| `interview.md` | Interview, peer, or examiner questions |
| `thought_leadership.md` | Optional writing angles and supporting evidence |
| `quizzies.md` | Self-assessment and recall |

For a different directory layout, skip the helper: create files directly from [templates.md](references/templates.md), keep links and tracking consistent, and go to step 6.

Done when the plan file exists and contains every chapter from step 3.

### 5. Generate the repository

Resolve `scripts/scaffold.py` from this skill's installed directory. Run it through the target learning project's `.venv`, never the skill directory or a global interpreter. If the `.venv` is absent, create it with `uv venv`; for a YAML plan, also run `uv pip install --python /path/to/learning-repo/.venv/bin/python pyyaml`.

```bash
uv run --python /path/to/learning-repo/.venv/bin/python python /absolute/path/to/create-learning-repo/scripts/scaffold.py /path/to/plan.json --out /path/to/learning-repo --dry-run
```

1. Run with `--dry-run`. On `error: invalid plan` or `invalid dependencies`, fix the named fields in the plan file and rerun. After three failed attempts, stop and report the remaining errors.
2. Review the warnings. Fill missing `completion_check` and `goal_check` from the plan; other warnings may stand if deliberate.
3. Run the same command without `--dry-run`.

For an existing repository whose plan changed, add `--update` instead. It creates new chapters, regenerates `README.md` and `PLAN.md`, merges `progress.md` (keeping status, tier, and ticked checkboxes), and refreshes `position`, `prev`, `next`, breadcrumb, and footer links in existing chapter files without touching learner content. Files listed under “needs manual update” had their generated markers edited; fix their navigation with targeted edits. Never use `--force` on a repository with learner work: it overwrites everything. Neither mode deletes files for chapters removed from the plan; report them to the user.

If the helper cannot run, create the files directly using [templates.md](references/templates.md), or read the shell option in [bash-fallback.md](references/bash-fallback.md).

Done when the helper exits 0 and the summary shows the expected chapter count.

### 6. Check the result

- Open `PLAN.md`, `progress.md`, and one representative chapter: briefs, completion checks, and links are present and correct.
- Every requested capability has coverage and a completion check; prerequisites come before dependent chapters.
- Deliberate exclusions and assumptions appear in `PLAN.md`.
- With a time budget, the total effort fits or the trade-off is stated.

Script success alone does not prove the plan is complete. Repair defects by editing the plan file and rerunning with `--update`.

Done when every check holds or a remaining defect is recorded for the report.

### 7. Continue to the requested outcome

Scaffolding produces briefs and empty study slots. If the request also asks for teaching content, author it now, loading the `author-chapter` skill when available. Report:

- what was created or changed, with the locations of the plan file, `PLAN.md`, and `progress.md`;
- material assumptions, exclusions, and effort trade-offs;
- any unresolved warnings, manual-update files, orphaned chapter folders, or blocked steps, with the input needed to proceed.

Include a tree and counts when they help the user navigate.
