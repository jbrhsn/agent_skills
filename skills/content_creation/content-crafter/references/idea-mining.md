# Idea Mining

Turns rough notes into base post ideas: one folder per idea in the target folder, each holding a short `draft.md` scaffold. The author writes the draft under its `## Your draft` heading, then asks this skill to adapt it for a platform.

Ideas are platform independent. Never name a platform, post format (such as a thread or carousel), or hashtag in a scaffold, and never write draft sentences for the author. This mode does not read or create `voice.md`, because the author is the one writing next.

## Steps

1. **Get the inputs.** Source notes: the file, folder, or pasted text the user gives. Target folder: the folder the user names. If the notes are missing, brainstorm: follow `references/idea-prompts.md`, which asks the author questions and saves their answers as the notes, then returns to step 2. If only the target folder is missing, ask for it in one message and stop; in a non-interactive run, state what is missing in the final message and write nothing. Never generate ideas from `series.md`, a topic, or a prompt alone: every idea comes from the author's notes or answers. Never modify the notes.
2. **Check the target folder.** Create it if it does not exist. Look for `series.md` directly in it, not in parent folders, and read it in full if present. It is free-form and written by the user: follow whatever it says about theme, readers, format, and numbering, and never create or edit it. Then read the title and `**Idea:**` line of the `draft.md` in each immediate subfolder, so existing ideas are not repeated.
3. **List candidates.** Go through the notes and list every distinct point, story, result, mistake, opinion, or decision, one line each. Also list each question someone asked the author, each process, tool, or routine they describe, and each common belief their notes contradict. Tag each candidate with one idea category (see "Idea categories").
4. **Test each candidate** against "What makes an idea worthy" below. Drop or merge the ones that fail.
5. **Fit the series, if `series.md` exists.** Reshape each surviving idea's angle, reader, and prompts to the series. If an idea cannot fit the theme without stretching what the notes say, leave it out and report it. Do not repeat an existing idea.
6. **Set the count from the notes.** Keep the ideas that pass, strongest first. Rich notes can give 10-15 ideas; notes with only 1 or 2 worthy ideas give that many, or at most 3. Never pad to reach a number, and do not go past 15. A number the user gives is a ceiling. If nothing passes, create no folders and say why.
7. **Write the folders.** For each idea, create `<target>/<idea-slug>/draft.md` from `assets/idea-draft.template.md` (see "Scaffold rules"). Never overwrite or edit an existing folder: if the slug is taken by a different idea, use `<idea-slug>-2`.
8. **Verify.** Run `uv run scripts/check_output.py <each new draft.md>` from this skill's folder and shorten any scaffold it reports (if uv is unavailable, count by eye). Each kept idea gets its own folder, every `draft.md` has every field, and nothing follows `## Your draft`.

## What makes an idea worthy

An idea must pass all of these:

| Test | Passes when | Fails |
|---|---|---|
| Traceable | A specific line in the notes is behind it | It comes from general knowledge, not the notes |
| Specific | It makes one claim or tells one story | A topic label: "Data quality tips" |
| One feeling | It carries one: frustration, relief, surprise, curiosity, or pride | Nothing a reader would feel |
| Easy to place | Its topic and its reader each fit in a short phrase | "For everyone" |
| Reader first | The reader gains something they can use or repeat | Only news about the author, with no lesson the notes support |
| Distinct | It has its own point | It restates another idea. The same topic with a different story or lesson counts as distinct. One event gives one idea: its cause, its cost, and its fix are not separate ideas |

Illustration, for the topic only: "Five data lessons from this year" fails as vague. "Why we stopped rebuilding tables nightly" is specific, but about the author. "Most slow pipelines redo work they already did" passes, if the notes back it.

A note can pass while still thin, such as a single line with one number. Filling it in is what the prompts are for.

## Idea categories

Lessons, Mistakes, Turning points, Opinions, Myths, How-to, Tools and resources, Behind the scenes, Audience questions. Pick the one that fits the idea's main point. The category is reported in the final message so the author can see the mix; it does not go in the scaffold.

## Scaffold rules

Keep it to one screen, under 150 words before `## Your draft`. It sets direction; it is not an outline. To fit: **Idea** at most 25 words, **Angle** and **For** at most 20 each, and 2-3 questions of at most 15 words each.

- **Title:** a working title that states the claim, not a topic label. It must be specific (a number, name, or concrete noun from the notes where there is one), relevant to the `**For:**` reader, carry tension (a gap, cost, conflict, or surprise), promise only what the notes can pay off, and run about 12 words or fewer. It is not a question.
- **Series:** only when `series.md` exists; otherwise delete the line. Add a number only if `series.md` defines numbering, continuing from the highest number in the existing folders.
- **Idea:** one sentence, two only if both fit in 25 words, using only what the notes say.
- **Angle:** one sentence: the specific take, and why it is not the obvious one.
- **Shapes:** one or two shapes the notes could fill: story, list, how-to, myth then reality, contrarian take, or before and after. Name a shape only if the notes hold its material (a story needs a moment, a list needs the items, a myth needs the belief and what contradicts it). Delete the line if none clearly fits.
- **For:** a role in a situation, and what they should think, do, or save afterwards. Use the series' readers if `series.md` names them.
- **From your notes:** a short quote, at most about 15 words, so the author can find the source.
- **What to add:** 2-3 questions (more only if `series.md` requires a detail), each specific to this idea, that help the author write it. Include at least one that draws out a concrete detail (a number, date, tool, or outcome) and at least one that draws out a first-hand element (a story, a mistake, or something they built, tested, or decided), because the later gap check needs both. When the shape is story or before and after, use the questions to draw out the moment: what they wanted, what got in the way, and what they were looking at when they realised. Add others as they fit: a before and after, a limit or trade-off, who would disagree. Add any detail `series.md` requires.

Every prompt is a question. Never state that something happened, and use only numbers from the notes or `series.md`. Weak: "Share a story about a time you failed." Strong: "Your notes mention the $12,000 gap: who found it, and what did that moment feel like?"

**Folder name:** the idea's title in lowercase words joined by hyphens, about 6 words at most, ASCII only. If `series.md` defines numbering, start with the number as the series writes it, such as `day-12-stop-rebuilding-unchanged-tables`.

## Final message

- The target folder, and whether `series.md` was applied
- If brainstorming ran, the path of the saved answers file
- The new folders, strongest first, with each title and its idea category; if every idea shares one category, say so
- Ideas left out and why: failed a test, repeated an existing idea, or did not fit the series. Leave out obvious non-ideas such as shopping items
- One line on the next step: write under `## Your draft`, then ask for LinkedIn, Medium, or X here, or, if a skill for videos is available, for a video; if they ask with it still empty, the skill interviews them first
