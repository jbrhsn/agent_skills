---
name: author-chapter
description: Writes or reworks teaching material that a learner reads and works through - a chapter, tutorial, guide or learning module of learning.md, examples.md and practice.md, told as a story with analogies and SVG visuals - on any topic, from notes, from a dull old chapter, or into the chapters of a learning repository. Use when asked to write, expand, rewrite or fill a lesson, chapter, module or tutorial, or to teach a topic in writing. Not for planning a roadmap, syllabus or repository, or for a quick explanation in chat.
---

# Author Chapter

Write a learning module that a person wants to read to the end, understands, and remembers. `<skill>` is the folder of this file.

The work goes: **start, plan, draw, look, write, check, second reader, reply.** One file, `visuals/plan.json`, holds your decisions; `scripts/chapter.py` asks for what is missing, calculates the examples, draws the visuals and checks the result. Lost the thread, or the conversation was summarized? `python3 <skill>/scripts/chapter.py next FOLDER` says where things stand.

| Request | Do |
|---|---|
| A topic, "teach me", "make a module" | All steps |
| Notes or another text to turn into a module | All steps, `start FOLDER --from notes.md` |
| An old chapter is dull or bad | All steps, `start` in its folder |
| A chapter of a learning repository | All steps, `start` in the chapter's folder; read [files.md](references/files.md) first |
| The plan is already made, `next` says "write" | Read the plan, open every picture, then step 4 |
| One small change, or only a quiz | Just do it, in the style of what is there |
| A roadmap or a new repository | Not this skill |

Make all three files unless the user wants fewer. Ask only if you cannot tell what the reader wants to be able to do. Otherwise decide, and say so in the reply.

## 1. Start

```bash
python3 <skill>/scripts/chapter.py start FOLDER
```

`FOLDER` is the folder the request names for the module, also if it does not exist yet, and never the folder of the notes.

It keeps a copy, finds what the learner wrote, and lists what the lesson must cover. Its work files lie in `FOLDER/_work/`, kept out of Git by a `.gitignore` in there that contains `*`. If you commit before the module is finished, check that this file exists, create it if not, and never force-add `_work/`. Read the brief, the notes, the neighbouring chapters it names, and **what the learner already wrote: an answer to their own question is the best part of the lesson.**

**Look up** what may have changed or what you are not sure of: versions, prices, limits, laws, medical and money matters, any study or percentage. Search the web if you can (the search tool may have to be loaded first). If you can't, write it with care and put it under `tell_the_user`.

## 2. Plan

Open `visuals/plan.json`: every field holds a hint, `<...>`, with its allowed values. [The plan of the example](assets/example/visuals/plan.json) shows them filled in. Write the whole plan at once, then `chapter.py plan FOLDER` until nothing is left to fix. Think in this order:

1. **`reader`, `goal`.** What the user says about themselves decides level, words and length. Only if they say nothing: a curious 15-year-old new to the topic. `minutes`: 10 to 20 for most. Somebody who found the old text too long gets a shorter one.
2. **`claims`.** Every "as I understand it", figure, study and limit in the request, notes, brief or old chapter, with your verdict. **A wrong claim is not an instruction**, even with "start from there": begin at the wrong picture and replace it. A bad figure that only the old text had: remove it, and tell the user instead of the reader. **A fact is missing that decides the result**: take the usual case, say so in the lesson, show how to find the own value and how much it changes. Two lines that contradict each other: quote both and say that it is open; never choose silently.
3. **`covers`, `added`.** `start` has filled in the list. A line you leave out gets `left_out` with the reason. In `added` goes every rule or fact that is not in the user's material, also a small one in an example: an invented rule taught as theirs is the worst mistake of all.
4. **`story`.** A person the reader can picture, a moment, and **something that visibly goes wrong**, best of all two facts that cannot both be true. `wrong_guess`: what the person first blames, and the reader with them. `real_reason`: the **one** cause behind it; it is the main idea of the chapter, and it explains **every** event of the story, also its times and numbers. In the end the same person meets the same situation and **does** something because of exactly this idea. `facts`: the invented case once and complete, who, when, how many; all files and pictures follow it.
5. **`hardest`.** Which step do most explanations only claim ("and so the colours cancel out")? Make it so small that the reader solves it by hand, with two things instead of a thousand, on a line instead of in space. Then show where the small case stops being true, and use the same small case to show what goes wrong in reality. `picture` shows the small case itself.
6. **`stages`.** Three to six, each a question that the one before left open. `like` compares with something familiar; two or three strong comparisons in all, not ten. `guess` is a question the reader answers before you do.
7. **`remember`.** Three to five short words. Their picture shows **what happens**. Best: one picture of the thing itself, with each word at the place where it happens. Else cards with small drawings of it, not a heart for "care". `forgotten`: what people forget most stands in it. The words come back in the lesson and the practice; show the picture again where the practice begins.
8. **`cases`.** Every example and task with a number or a rule goes in here **before** you write it, and the script calculates it. Rules with steps become `tables`. `traps` are mistakes people really make: each must lead to another result, or the example teaches nothing. **Every "You got 6? Then you forgot the box" in the text needs its trap here**, so that it is calculated.

```json
"tables": {"fee": [[2, 3], [5, 7], [null, 12]], "word": [[4, "cheap"], [null, "dear"]]},
"cases": [{"name": "Ada's parcel", "in": "learning.md", "calc": "fee(1.5 + 1) + 1", "then": "word", "answer": 8, "result": "dear",
           "traps": [{"forgets": "the 1 kg of the box", "calc": "fee(1.5) + 1"}]}]
```

9. **`reader_runs`.** For code or commands: what must the reader be able to run? The lesson shows it as code, complete enough to work, above all the step the chapter is named after. **Run it** on a small nasty sample before you write about it; a part that needs a key or an account is replaced by a small stand-in. What the reader has already built is not explained again.
10. **`examples`** (three to five). Each shows a side that the lesson does not: another setting, a limit, a mistake. At least one `goes_wrong`.
11. **`practice`** (three to six tasks). `trains`: the rule or step it trains. **Every rule that people forget gets a task**, also "which one goes first?" and "what if it changes later?". From easy to real, of different `kind`. **A task is a new situation, not the lesson's with other digits**: one more condition, the other direction, something missing, too much information. The last one is the user's own goal as a whole. In a repository the planned tasks stay as they are; put a new case into the lesson or under `## Extra:`.
12. **`replies`**, for topics about people: at least four things the other person may say, silence too, and one where the reader is wrong. They go into the lesson or the examples.
13. **`visuals`.** Next step.

## 3. Draw and look

Read [pictures.md](references/pictures.md): the kinds, with an example of each. You say what a picture shows; the script draws and places it.

- About one for each stage, in the lesson where the reader needs it, and at least one in `examples.md` or `practice.md`.
- **Test for each: what does the reader see here that the text does not give?** That is a place, a size, an order, a change, a contrast, who does what to whom. Sentences in boxes are not a picture.
- One shows what goes wrong in the opening scene, one the hardest step in small, one the comparison beside the real thing, one is the picture to remember.
- Same people, objects and numbers as in the text.

**Drawing needs a browser**, which measures the pictures. An installed Chrome, Edge, Chromium or Brave is used. If the script finds none, tell the user that a headless Chrome of about 100 MB would go into `assets/tools/chrome/` of their project, and after their yes run `python3 <skill>/scripts/browser_setup.py`; it ends with `Setup complete.` They don't want it, or it can't be installed? Then `draw` and `check` cannot finish: write the texts from the plan without pictures, go through step 5 yourself, and say in the reply that pictures and check are missing.

`chapter.py draw FOLDER` draws them and makes one overview. **Open it and look at each one.** Then `chapter.py seen FOLDER NUMBER`; the number stands at the bottom of the overview.

## 4. Write

Read [the finished example](assets/example/learning.md) once, with its [examples](assets/example/examples.md) and [practice](assets/example/practice.md): that is the level. Its topic, people and sentences are not for you to copy.

**`learning.md`**
- The first sentence stands inside the scene. No "In this chapter", no "Imagine", no definition.
- Write as a friend who knows the subject talks: you, short paragraphs, plain words, now and then a light remark. No hype.
- **Show first, then name it.** The reader sees the thing happen; then it gets its term.
- Ask the guess, and let the reader stop there: the answer, and any picture that gives it away, comes after the next paragraph begins, or is folded.
- **The hardest step gets the most room.** Go through the small case line by line. If a sentence says that something "solves", "handles" or "takes care of" it, show how.
- Every value and rule the reader needs stands in the text, not only in a picture. Say each thing once.
- The reader has no notes, no brief and no plan: never "the notes say". Something is not settled? Give what is safe to do until then, and say whom to ask.
- Headings are the reader's question or what happens next, never "Introduction", "Summary" or a level.
- Before the end: one worked case with all the reasoning, then one for the reader with the answer folded in `<details>`.
- The end returns to the first scene. Then the picture to remember. No list that repeats everything.
- Invented people are fine; say once at the end that they are invented.

**`examples.md`**: opens with what these cases add. Each one is a short scene, the reasoning, and one line to keep.

**`practice.md`**: each task is a small scene with a reason, everything the reader needs to solve it (all numbers, all conditions), the minutes, and the first move. Above the fold stands only the form of the answer: "Write down one number and one sentence with the reason." In `<details>`: what a complete answer contains, the answer, the usual mistake and how to recognize it.

All three link to each other. A learner's notes, answers, results and status stay word for word.

## 5. Check

```bash
python3 <skill>/scripts/chapter.py check FOLDER
```

It wants proof: for each point of `covers`, `claims` and `notes_answered`, some words of the lesson that teach it. If you have to search for them, the lesson does not teach it: write it, don't bend the plan. `FIX` must go. `CHECK` needs a correction, or a reason of your own; a reason is written nowhere.

**Second reader.** When the files are in order, the script makes a folder for somebody who has not written the text. **Start another agent with the task it prints**, word for word, a model like yourself or a stronger one; it must not see your plan or your conversation. If you cannot start one, read it yourself as a stranger, solving every task before you open its answer.

Then go through the findings and write `done` for each: `changed:`, `extended:` or `kept:` with why the reader is mistaken. Repair in every place where it stands, plan and pictures included. **If a paragraph needs a second patch, write it anew.** A known fault is repaired, never delivered with an apology. Then `check` again; a second reading is not needed.

## 6. Reply

Short: where to begin and how long it takes; what was wrong or open in the material (the script prints it under "For the reply"); what you added; what you did not look up; the picture to remember. No work reports: not how often you corrected it. Claim nothing that you did not do: for each "the module says..." find the line.

**Then wait.** Only after the user says that it is good: `chapter.py clean FOLDER`. It removes `_work/` and keeps the texts, the visuals and the plan. If you rewrote an old text, say before you ask for the yes that its copy lies in `_work/before/` and goes too.
