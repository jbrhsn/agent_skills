# Author Chapter

<p align="center">
  <img src="../../../assets/readme/hero-author-chapter.svg" alt="Lessons told as a story: one connected story with examples, analogies and guesses" width="100%">
</p>

Writes a learning module: a lesson told as a story, worked examples and practice, with pictures it draws itself. It works for any topic: from nothing, from your notes, from a dull old chapter, or inside a learning repository.

| You get | What it holds |
|---|---|
| `learning.md` | The lesson: a person, something that goes wrong, and the one idea that explains it |
| `examples.md` | Three to five cases, each with a side the lesson did not show |
| `practice.md` | Three to six tasks, with the answers folded away |
| `visuals/` | The pictures as SVG, and the plan behind the module |

## See one

Two pictures from the [finished example](assets/example/learning.md), a lesson on how a canal lock lifts a boat with no pump:

<p align="center">
  <img src="assets/example/visuals/both-open.svg" alt="Cut through the lock from the side: both valves are open, water runs straight through, and the boat stays down." width="49%">
  <img src="assets/example/visuals/shut-fill-level-go.svg" alt="Four small cuts through the lock: Shut, Fill, Level, Go." width="49%">
</p>

The first shows what went wrong in the opening scene, the second is the picture to remember. Its [examples](assets/example/examples.md) and [practice](assets/example/practice.md) are there too.

## How it works

<p align="center">
  <img src="../../../assets/readme/diagram-author-chapter-steps.svg" alt="Start, plan, draw and look, write, check, second reader. What the second reader finds is repaired and checked again." width="100%">
</p>

One file, `visuals/plan.json`, holds the agent's decisions, and `scripts/chapter.py` leads through the steps. If the conversation breaks off, `chapter.py next` says where things stand.

The script checks that:

- each doubtful claim the agent noted has a verdict
- examples with numbers or rules are calculated, with the usual mistakes too
- every point of your notes or brief is in the lesson, or left out for a stated reason
- answers stay folded, and each task holds the numbers it needs
- the learner's own notes and results are still there, word for word

Then a second agent, which has seen neither the plan nor the conversation, solves every task before opening its answer and lists weak places. The author repairs them, or says why the reader is mistaken.

The reply tells you what was wrong in the material, what was added, and what was not looked up.

## The shape of a lesson

<p align="center">
  <img src="../../../assets/readme/diagram-author-chapter.svg" alt="A chapter opens on a scene, shows examples, asks for a guess, applies the idea, and closes the loop" width="100%">
</p>

Without other information it writes for a curious 15-year-old who is new to the topic, for 10 to 20 minutes of reading.

## The pictures

The agent describes what a picture shows. The script places everything and measures in a browser whether words overlap or are cut off. There are eleven kinds:

<details>
<summary><b>Show all eleven</b>: scene, steps, scale, page, bars, plane, sum, grid, talk, ladder, timeline</summary>

<p align="center">
  <img src="assets/kinds.png" alt="The eleven kinds of picture the skill can draw, one example of each" width="100%">
</p>

</details>

## Good to know

- **Your old text.** `start` copies it to `_work/before/`. That copy is deleted with `_work/` after you say the result is good, so keep your own if the folder is not in Git. `_work/` has its own `.gitignore`, so a commit halfway does not include it.
- **Learning repositories.** In a repository from [create-learning-repo](../create-learning-repo/README.md) the brief, the planned tasks, your notes and your progress stay as they are. The lesson is written above the brief.
- **Other skills.** None is needed. If a picture fits none of the eleven kinds, the agent looks for an installed skill that draws, such as [image-studio](../../content_creation/image-studio/README.md), or else draws it itself.

## External dependencies

You need Python 3.9 or newer; there are no packages to install. Drawing and checking also need a browser:

| What | When | Where it goes |
|---|---|---|
| Headless Chrome from Google's Chrome for Testing, about 100 MB | Only if no Chrome, Edge, Chromium or Brave is found, and after you agree | `assets/tools/chrome/` at the root of the repo you work in |

The folder gets its own `.gitignore`, so nothing in it is committed, and other skills in the repo may share it. Delete it at any time. `IMAGE_BROWSER` names a browser of your own.

## Example requests

> Teach me how vaccines work, as a chapter I can read tonight.

> Turn `notes.md` into a module for new colleagues.

> This chapter is dull. Rewrite it.

> Write chapter 3 of my learning repository.

## Files

| File | Use |
|---|---|
| [SKILL.md](SKILL.md) | The steps |
| [references/pictures.md](references/pictures.md) | The kinds of picture, with an example of each |
| [references/files.md](references/files.md) | Chapters of a learning repository |
| [assets/reader.md](assets/reader.md) | What the second reader is told |
| `assets/plan.json` | The empty plan that `start` copies |
| `scripts/chapter.py` | The commands `start`, `plan`, `draw`, `seen`, `check`, `next`, `things`, `clean` |
| `scripts/pictures.py` | Turns a description into an SVG |
| `scripts/browser_setup.py` | Finds or installs the browser; `--check` changes nothing |
| `assets/things.json.gz` | 1,369 objects to draw with, from Microsoft's Fluent Emoji (MIT, see `assets/LICENSE-things.txt`) |
