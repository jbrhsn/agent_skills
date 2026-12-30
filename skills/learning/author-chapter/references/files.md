# Chapters of a learning repository

For a repository with a `PLAN.md`, a `progress.md` and one folder per chapter, whose `learning.md` holds a brief, or something similar. The repository refreshes its own text when the plan changes, and it finds that text by marks. So:

| In the files | You |
|---|---|
| `<!-- brief ... --> ... <!-- /brief -->` in `learning.md` | Leave unchanged, marks included. Write the lesson above `## Brief`, below the line with the chapter number |
| `<!-- A full lesson can be written here ... -->` | Remove it, the lesson takes its place |
| `<!-- task ... --> ... <!-- /task -->` in `practice.md` | Leave unchanged, with the heading above it. These tasks are the plan |
| `**My result:**` and what stands behind it | Leave unchanged. If there is a result, use it in the lesson |
| `## My notes` | Leave unchanged. Answer the questions in the lesson |
| `## Sources` | Under the learner's lines: "Consulted while writing:" and only what you opened |
| The part between `---` at the top, and the links below the last `---` | Leave unchanged. `status` records the learner's progress, not yours |
| `examples.md` does not exist | Create it, link it from the lesson and the practice, and end it with the same links as the other files |

**The planned tasks.** Between the end mark of a task and `**My result:**` you may put a first step, hints and a folded solution. An introduction goes above the first task. Tasks of your own come after the planned ones, with their minutes, under `## Extra: ...`; say in the reply that they are not in the planned hours. In `plan.json` the planned tasks are listed under `practice` with exactly their headings.

**The lesson and the tasks.** If a task is to build what the lesson teaches, the lesson shows the parts that carry the idea, on a small case. The complete solution is folded in the practice, below hints.

**The neighbours.** Read the brief of the chapter before and after. Teach nothing twice, promise nothing that is not there. If two chapters contradict each other, tell the user; change only your own.

**An older repository** has empty fields such as `Task`, `Tier` and `What done looks like`, or one section for each level. Fill the task fields and keep the labels; leave the learner's fields (`What I actually did`, `What broke`) empty. Levels say how deep to go and are never headings: move a learner's note from such a section to `## My notes`, word for word.
