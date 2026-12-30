---
name: create-learning-repo
description: Designs or reviews a learning roadmap, organizes a syllabus, or scaffolds a learning repository with chapter briefs, first tasks, a schedule and progress tracking. Use when asked to plan or structure learning, interview preparation, or exam study, or what is wrong with a study plan. Not for writing the chapter content itself or for a plain explanation of a topic.
---

# Create Learning Repo

Turn a learning goal into a path the learner can start today and finish in the time they have.

`<skill>` below is the folder of this file. The plan is one JSON file; a script checks it, does the arithmetic and writes the files. Your part is the thinking in it.

## What to deliver

| Request | Deliver | Steps |
|---|---|---|
| "Create / set up a learning repo" | Repository | 1 to 5 |
| "Plan / roadmap / syllabus / study plan" | One plan file (`--plan-only`), no repository. In chat only if the user wants no file | 1 to 5 |
| "Review my plan", "what's wrong with it?" | Findings in chat. Nothing of theirs is changed or created | Only [review.md](references/review.md) |
| "Improve my plan" | The changed plan, keeping what works | review.md, then 2 to 5 |
| Add or change something in a repo made before | Same repo | "Changing a repo" below |
| "Explain X" | Not this skill: just answer | |

Ask only if you cannot tell what the learner wants to be able to do; then ask everything in one message. Otherwise decide, and write what you assumed into `assumptions`. "I'm curious about X" is a valid goal.

## 1. Look things up first

If the request names a product, vendor, exam, certificate, version, library, law or price, open its official page before planning, even if you are sure: exams are replaced and services are switched off, and memory does not know. Ask three things: does it still exist, is this the current version, what changed?

**Do the same for whatever you choose yourself.** Everything the plan depends on and that somebody can switch off goes into `services`, by function ("X: fine-tuning"), not only by vendor, with the page that shows its status. For an API or tool this is the page of deprecations or changes: a tutorial that still explains it proves nothing. If a page refuses you, look for another official one; else the status is `unchecked`, and the reply says so. Note the rest you looked up in `research_notes`.

Then list every claim in the request in `claims_checked`: "you have to...", "first you need...", "X doesn't support...", an exam code, a version, a well-known figure or rule about people ("X% of...", "it takes N days"). For such a figure find the original study: what was measured, and does it say this? **A wrong claim is not an instruction.** Build the right way, and say so at the top of the reply. If it can be tried cheaply, let the first chapter try it, so that the learner sees it themselves. If the request rests on the wrong claim ("so give me mostly..."), the plan follows the facts, not the "so". A plain wish ("I prefer MySQL", "leave out theory") is not a claim: follow it.

## 2. Think in this order

Each decision goes into the plan, and the script asks for it. The example in brackets is [example-plan.json](assets/example-plan.json): a potter who wants to photograph 30 pieces for a web shop. **Read that file once: it shows the format and the level.** Its topic and wording are not for you to copy.

1. **The final test** (`goal_check`). What will the learner show at the end, and how good is good enough? Everything else is chosen backwards from this. (Not "take good product photos" but "30 of 30 pass five rules".)
2. **What they already know** goes out. Someone who has written Python for four years needs no chapter on it; use it as a bridge instead.
3. **The time** (`weeks`, `hours_per_week`, `verdict`). Plan 85 to 90% of it, because one chapter always overruns. If the time is too short for the goal, say it plainly in `verdict` and shrink the goal; never squeeze.
4. **Something crude works early** (`early.first_result`), in the first quarter of the hours. Every later chapter then repairs a weakness the learner has seen. (Three poor photos online on day one, before anything about light.) The usual mistake is to put the parts in a row, so that nothing works until the last one is done.
5. **Measure before improving** (`early.first_measure`). Whoever improves without a measure is guessing. (The five rules come before the light.)
6. **Order.** For each chapter ask: what must the learner already be able to do, and already have, for each task? Is that in an earlier chapter? If not, move it.
7. **One project of their own.** Each chapter leaves a piece of it (`leaves`): real documents, real data, their own week. No toy exercises that are thrown away.
8. **Cut by name** (`excluded`), each with its reason and when it is worth coming back to. Fewer, larger chapters: 4 to 9 are enough for up to 60 hours.
9. **What goes wrong in the real thing?** Think of the first week of real use: who misuses it, what is private, what does it cost, what breaks? What the goal needs of this belongs in.

Set `kind` (building, exam, interview, craft, habit, curiosity) and read its section in [goal-types.md](references/goal-types.md): it says how these nine points look there.

## 3. Write the plan file

All fields are in [plan-schema.md](references/plan-schema.md). Up to about 12 chapters use the flat `chapters` list. Save it as `plan.json` inside the repository folder (`<repo>/plan.json`; it stays there for later changes), or as `<name>.json` beside a single plan file.

What makes a chapter good:

| Field | Weak | Strong |
|---|---|---|
| `name` | Lighting | Control the light |
| `completion_check` | Understands how light affects photos | The same glazed piece, taken on two days, passes all five rules both times |
| `tasks[].do` | Practise with different set-ups | Photograph one shiny piece eight times, change one thing each time, judge all eight |
| `leaves` | Knowledge of lighting | A marked place with a sketch of the distances |
| `pitfall` | Not practising enough | Changing two things at once, so you don't know which helped |

- **Tasks:** each chapter has at least one that can be started the moment it is opened: what to do, with what, when it is done, how many minutes. Work the minutes out from the text: three runs of 20 minutes, each judged for 5, are 75, not 60. Reading and tasks together must not exceed the chapter's hours.
- **Resources:** one or two per chapter, the official or best one, with the part to read. Open each before you set `"checked": true`. Never write an address from memory as if you had seen it. Nothing suitable found, or the tasks need no reading: leave it out, an empty list is fine.
- Don't write the lessons. The brief says what to do and how far to go.

## 4. Check, then write

```bash
uv run <skill>/scripts/scaffold.py <repo>/plan.json --out <repo> --dry-run
uv run <skill>/scripts/scaffold.py <repo>/plan.json --check-links
uv run <skill>/scripts/scaffold.py <repo>/plan.json --out <repo>
```

For a single plan file add `--plan-only` and give `--out <name>.md`. Without `uv`, `python3` does the same; nothing is downloaded.

`FIX` lines must go before anything is written. `CHECK` lines need a correction or a reason you could tell the user. Correct the plan file, never the generated files, and don't invent something only to silence a line.

Without `FIX` lines the dry run lists every task with what it uses. **Go through that list before you write:** each thing is in the learner's hands already, or an earlier task makes it. A recording, a list, a second person or a data set that no task produces is a hole. Look at the minutes there too.

Then open the finished plan and the first chapter, and read them **as the learner on the first evening**:

- Do I know within a minute what to do now, and have I got everything it needs?
- Is each thing I need in chapter N taught before N? Go through them one by one.
- Do names and figures agree everywhere (the final test, the checks, the tasks)?
- Would passing all the checks really mean that I pass the final test?
- Did everything the user asked for arrive, or is it named under "Left out"?

Correct the plan file and run the command again with `--update`.

If the user also asked for lessons: check whether an available skill writes chapters or tutorials, and give it the path of each `learning.md`, whose brief it follows. None there: write them yourself above the brief, one at a time.

## 5. The reply

Short, in this order, with the figures the script printed under "For the reply":

1. What was wrong or outdated in the request, in one or two sentences with the source.
2. Whether the time is enough, honestly. With a fixed date: the point at which to decide whether to move it.
3. The path: one line per week or chapter.
4. What to do first, and the file to open.
5. What you assumed and left out, only what could change their mind. What you could not check.

Say only what is in the files. Name nothing as checked that you did not open.

## Changing a repo

Change its `plan.json`, then run with `--out <repo> --update`, first with `--dry-run`. Generated text is refreshed everywhere; notes, results, ticks and written lessons stay. The script lists what it left alone because someone edited it, or because an older version made it: change those by hand, only the outdated sentence. Chapters that left the plan are kept and named; tell the user. **Never use `--force` once the learner has started: it overwrites their work.**
