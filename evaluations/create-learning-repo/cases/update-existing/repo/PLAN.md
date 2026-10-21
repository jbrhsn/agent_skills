# Plan

## Goal

Use Git confidently for solo projects: record work, try ideas on branches, and combine them safely.

**Goal check:** Starting from an empty folder, build a small project history with two branches and merge them, explaining each command's effect.


- **Profile:** technical
- **Ladder:** Junior → Senior

## Assumptions

- Learner is comfortable with a terminal but has never used version control.

## Roadmap

Read in this order. Completion checks describe evidence of learning; the files start as briefs, not completed lessons. Effort estimates, when supplied, include study and practice and depend on starting knowledge.

| Chapter | Purpose | Coverage and depth | Prerequisites | Completion check | Effort |
|---|---|---|---|---|---|
| [Commits](01-everyday-git/01-core-workflow/commits/learning.md) | A commit is the unit of history; everything else builds on it. | Recording changes: git init, git commit, commit messages; Reading history. Chapter depth: Explain what a commit records and inspect history with git log. | None specified | Make three commits in a new repository and explain what each one recorded using git log and git show. | 1 hour |
| [Branches](01-everyday-git/01-core-workflow/branches/learning.md) | Branches let you try an idea without disturbing working code. | Creating branches; Switching branches. Chapter depth: Create, switch, and list branches; explain that a branch is a movable pointer. | Commits | Create a feature branch, commit on it, switch back, and explain why main is unchanged. | 1 hour |
| [Merging](01-everyday-git/01-core-workflow/merging/learning.md) | Merging brings finished work back together. | Fast-forward merges; Three-way merges. Chapter depth: Fast-forward and three-way merges; recognise when each happens. | Branches | Produce one fast-forward and one three-way merge and explain the difference in git log --graph. | 1.5 hours |

## Structure

```
repo/
├── 01-everyday-git/
│   ├── 01-core-workflow/
│   │   ├── commits/
│   │   │   ├── learning.md
│   │   │   ├── examples.md
│   │   │   ├── practice.md
│   │   ├── branches/
│   │   │   ├── learning.md
│   │   │   ├── examples.md
│   │   │   ├── practice.md
│   │   ├── merging/
│   │   │   ├── learning.md
│   │   │   ├── examples.md
│   │   │   ├── practice.md
```

<!-- Keep this summary and the input plan.yaml or plan.json consistent when scope changes. The scaffolder reads that input, not PLAN.md. Preserve existing learner work when updating files. -->
