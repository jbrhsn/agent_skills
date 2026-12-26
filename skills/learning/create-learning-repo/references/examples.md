# Representative requests

Constructed examples of how `SKILL.md` routes and completes a request. Names, topics, and numbers vary on purpose; they are not templates.

## Normal: broad goal, repository requested

Request: “Set up a learning repo so I can get comfortable with personal finance. No deadline.”

- Route: create a repository, steps 1–7.
- Step 1: the goal is exploratory, which is enough. Assume an adult beginner and record it. No questions needed.
- Step 3: profile `practice`; three short sections (budgeting, debt, saving and investing basics). Each chapter has a check such as “Build a one-month budget from your own last statement and explain one category you would cut.” Investing products beyond index funds are deferred and listed in `excluded`.
- Steps 4–6: `plan.json` with default files; dry run shows two warnings for missing `serves`, accepted as deliberate; real run exits 0.
- Report: repository path, plan file, `PLAN.md`, `progress.md`, the beginner assumption, and the deferred topics.

## Edge: plan grows after learning has started

Request: “Add a chapter on window functions after Joins in my SQL repo.” The learner has already marked Filtering as `learning` and written notes.

- Route: improve the plan, then regenerate with `--update`.
- Step 4: add the chapter to the existing plan file after Joins, with `builds_on: [Joins]` and a completion check.
- Step 5: `--dry-run --update` first. It lists the new files and the existing files whose navigation will refresh; one file appears under “needs manual update” because the learner wrote below its footer. The real run keeps Filtering's status and notes.
- Report: the new chapter, the refreshed files, and the one file whose `next` link needs a manual edit.

## Review only: findings, no edits

Request: “Here's my 12-week ML plan — what's wrong with it?”

- Route: step 2 only. Do not edit the plan or create files.
- Findings, each with effect and correction: weeks 3–4 use gradient descent before calculus is introduced (reorder or add a prerequisite chapter); no chapter has a completion check (add one per chapter); weeks 9–12 total more hours than the stated 5 hours a week (cut the optional reinforcement-learning section).

## Out of scope: explanation only

Request: “Explain how DNS works.”

- Route: not this skill. No plan or repository is wanted; answer directly, or, for a full chapter, use an available skill that writes teaching material. If the user later asks for a networking curriculum, that request returns here.
