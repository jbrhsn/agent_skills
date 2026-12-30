# Create Learning Repo

<p align="center">
  <img src="../../../assets/readme/hero-create-learning-repo.svg" alt="A learning goal, turned into a route: chapters, a roadmap and progress tracking" width="100%">
</p>

Turns a learning goal into an ordered path of chapters, planned for the time you have. It also reviews a plan you already made.

| You ask for | You get |
|---|---|
| A learning repository | One folder per chapter with a brief and first tasks, a schedule and progress tracking |
| A plan, roadmap or syllabus | One plan file, no repository |
| A review of your plan | Findings in chat, the most harmful first, and a better version if order or hours change much. Your plan stays as it is |
| An improved plan | The changed plan, keeping what works |

It fits things you build, exams, job interviews, crafts, habits and plain curiosity.

## How it works

<p align="center">
  <img src="../../../assets/readme/diagram-create-learning-repo.svg" alt="Goal, plan.json, scaffold.py, repository" width="100%">
</p>

**Facts first.** What your request takes for granted is looked up before planning, and so is everything the plan depends on, such as services, tools and exam versions. A wrong claim is corrected openly instead of obeyed.

**Then nine decisions.** Each one is a field of the plan, so the script can ask for a missing one:

<p align="center">
  <img src="../../../assets/readme/diagram-learning-decisions.svg" alt="The final test, what you already know, the time, something crude works, measure then improve, the order, one project of your own, cut by name, what goes wrong for real" width="100%">
</p>

**Then the check.** `FIX` lines have to go before a new repository is written; `CHECK` lines need a correction or a reason. Then the agent reads the result once more as the learner on the first evening.

## What the repository looks like

```
product-photos/
├── README.md            where to start
├── PLAN.md              final test, schedule, all chapters, what was left out
├── progress.md          tick off tasks and checks
├── plan.json            the plan itself: change this, not PLAN.md
├── 01-.../
│   ├── learning.md      why, what to read, when you are done, your notes
│   └── practice.md      tasks with minutes, and room for your results
└── 02-.../
```

The [example plan](assets/example-plan.json) shows the level: a potter who wants to photograph 30 pieces for a web shop. The chapters are briefs, not lessons. For lessons, use [author-chapter](../author-chapter/README.md) or ask the agent to write them.

## Changing it later

Change `plan.json` and run the script with `--update`. Your notes, results, ticks and written lessons stay.

| Mode | What `scripts/scaffold.py` does |
|---|---|
| `--dry-run` | Checks only, and lists every task with what it uses |
| default | Writes the repository; refuses while `FIX` lines are left; leaves existing files alone |
| `--plan-only` | Writes one plan file with schedule and tasks |
| `--update` | Refreshes generated text in a repository and names what it left alone. With `--plan-only` it writes the plan file anew |
| `--check-links` | Asks the links of resources, tasks, claims, services and practice questions whether they exist (uses the internet) |
| `--allow-gaps` | Writes although `FIX` lines are left |
| `--force` | **Overwrites every file, including your work** |

No mode deletes files. Chapters that left the plan are kept and named.

`scripts/review.py` serves reviews: it finds what stands before the thing it needs, adds up the hours, and names every difference between your plan and the better version that no finding explains. It writes nothing.

## External dependencies

You need [`uv`](https://docs.astral.sh/uv/) or Python 3.9 or newer. With a JSON plan nothing is downloaded. Only an older `plan.yaml` needs PyYAML, which goes into `assets/tools/cache/` of the project you run it from and is kept out of Git there.

## Example requests

> Set up a learning repo for RAG. I know Python and have 5 hours a week for 8 weeks.

> I have an AWS exam in three weeks. Make me a study plan.

> What is wrong with this study plan?

> I'm curious about astronomy. Where do I start?

## Files

| File | Use |
|---|---|
| [SKILL.md](SKILL.md) | The steps |
| [Goal types](references/goal-types.md) | How the nine decisions look for each kind of goal |
| [Plan schema](references/plan-schema.md) | All fields, and what is required |
| [Review](references/review.md) | Reviewing an existing plan |
| [Example plan](assets/example-plan.json) | A finished plan at the expected level |
