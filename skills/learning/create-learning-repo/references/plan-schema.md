# Fields of the plan file

A finished one is `assets/example-plan.json`. **F** means that the script writes nothing without it.

## The plan

| Field | | What goes in |
|---|---|---|
| `repo_name` | F | Short name with hyphens |
| `title` | | Readable title |
| `goal` | F | What the learner will be able to do, one or two sentences |
| `goal_check` | F | The final test: what is shown, how good is good enough |
| `kind` | F | `building`, `exam`, `interview`, `craft`, `habit` or `curiosity`; the nearest one |
| `claims_checked` | F | List of `{"claim", "finding", "source", "checked"}`: what the request takes for granted. `[]` if it claims nothing. `source` is a link, or "not checked". `checked` is true only if you opened that page |
| `services` | F | List of `{"name", "status", "finding", "source"}`: every API, tool, package, platform or exam the plan depends on, by function. `status`: `active`, `ending`, `gone` (the script refuses) or `unchecked`. `source`: the page that shows it. `[]` for pencil and paper |
| `early` | F | `{"first_result": chapter, "first_measure": chapter}`, exact names; may be the same chapter. For `craft` and `interview` also `"first_audience"` (F): where another person sees, hears or judges it for the first time |
| `weeks`, `hours_per_week` | | Numbers. Leave out only if the user gave no time |
| `verdict` | F with a time | Is the time enough? Honest, one or two sentences |
| `session_minutes` | | Length of one sitting, if known. The script then plans by session, or by day when there are seven a week |
| `deadline` | | A fixed date or event ("exam in 3 weeks") |
| `decision_point` | F with a deadline | `{"after": chapter, "rule": "below 60%: move the exam"}` |
| `practice_source` | F for an exam | Where the practice questions come from: name, link, free or paid. Or "none found", and what to look for |
| `level` | | What they can already do |
| `excluded` | | List of texts: what is left out, why, when to come back |
| `assumptions` | | List of texts |
| `research_notes` | | List of texts: what you looked up, with link and date |
| `chapters` | F | The list of chapters. For more than about 12, `sections` instead: each has `name`, `arc` and `modules`; each module has `name`, `arc` and `chapters` |

## A chapter

| Field | | What goes in |
|---|---|---|
| `name` | F | Something one can do, different from all others |
| `purpose` | F | Why it is here, and why at this point |
| `leaves` | F | The piece of the learner's project that exists afterwards |
| `completion_check` | F | What the learner does or shows, with a number or pass mark |
| `hours` | F | A number, reading plus tasks |
| `topics` | F | Three to six: a text, or `{"name", "covers": [...], "depth"}` |
| `tasks` | F | At least one: `{"title", "do", "use", "done_when", "minutes"}`. `"long": true` if it needs more time in one go than a session. `"questions": 10` for the number of exam questions in it |
| `resources` | | `{"title", "url", "read", "minutes", "checked"}`. `read` is the part to read. Without `url` for a book or manual. `checked` is true only if you opened the page. Titles differ within a chapter |
| `pitfall` | | The mistake most people make here |
| `depth` | | How far to go, and where to stop |
| `builds_on` | | Exact names of earlier chapters, only real prerequisites |

## Figures that belong together

- Minutes of `resources` and `tasks` of a chapter: at most its `hours`. With `session_minutes`, at least three quarters of them, or the days cannot be planned.
- `hours` of all chapters: 85 to 90% of `weeks` x `hours_per_week`.
- `minutes` of a task: everything its text says, with repetitions, review and setting up. The script adds up the minutes named in the text and compares.
- One chapter: at most about a third of all hours.
- No task longer than a session, unless it is `long`.

## What is written

A repository has `README.md`, `PLAN.md` with the schedule, `progress.md`, and one numbered folder per chapter with `learning.md` (why, what to read, when done) and `practice.md` (tasks with room for results). Text between `<!-- brief ... -->` or `<!-- task ... -->` marks is generated: it is refreshed with `--update` and should be changed in the plan file.

More files per chapter only on request, with `"chapter_files": ["learning", "practice", "examples", "interview", "quizzies", "thought_leadership"]`. These four are empty forms that somebody still has to fill, so say so.

If the user wants another folder layout, let the script write the repository in a temporary folder and move its contents, correcting the links.

An older `plan.yaml` still works; see the message of the script. Older plans lack some fields marked F: `--update` lists them and goes on.
