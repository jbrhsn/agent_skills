# git-basics

Use Git confidently for solo projects: record work, try ideas on branches, and combine them safely.


## How this repo is organised

```
section/            numbered, broad area
  module/           numbered within its section
    chapter/        a coherent unit of study - selected chapter files
  learning.md             Tiered explanation of every topic in the chapter.
  examples.md             Worked examples or specimens to study, with sources or original-example labels.
  practice.md             Tasks you do, not read. Each one should be small enough to finish in a sitting.
```

Every generated file starts as a **stub**. Its brief guides the content and depth. Adapt the prompts to your goal, and fill the material yourself or with an agent; keep model answers separate from your own attempts.

## The ladder — `technical` profile

**Junior** → **Senior**

- **Junior** — You use it correctly when someone tells you to.
- **Senior** — You choose it under real constraints and know what it costs.

Start with the linked roadmap in `PLAN.md`, then follow chapter order. `learning.md` has one section per selected rung. Use each chapter's completion check to decide when to move on; filled headings and activity slots alone do not demonstrate the capability. Where an older plan lacks a check, define one from its goal and depth before studying.

## Tracking

Every file carries the same frontmatter: `status` (`todo` → `learning` → `drafted` → `mastered`) and `tier_reached` (`none` → the top rung you can defend). `builds_on`, `enables`, `prev`, and `next` say how the chapter connects to the rest — follow them rather than reading the tree top to bottom.

## Files

- `PLAN.md` — linked roadmap with chapter assignments and completion checks. Generated from the input plan.json or plan.yaml: to change scope, edit that file and rerun the scaffolder with `--update`, which keeps learner work and progress. `--force` replaces every file and resets progress. Removed chapters and deselected files are never deleted.
- `progress.md` — tracker.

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
