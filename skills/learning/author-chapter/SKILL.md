---
name: author-chapter
description: Writes or revises substantial teaching material such as chapters, tutorials, guides, and learning modules, or fills learning-repository stubs, adapting depth and format to the learner. Use when asked to write, expand, or rework teaching content a learner will read and work through. Not for roadmaps, syllabi, or repository scaffolding.
---

# Author Chapter

Turn a small note or brief into a complete learning chapter that reads like an engaging blog post: conversational, full of examples, analogies, and short stories. It takes a beginner from first contact to a confident grasp of what an experienced practitioner knows about the topic's core. Completeness is relative to the learning goal, not every related subject. Match explicit requests for another audience, format, or depth. Length is not a constraint: write as much as keeps the reader learning and engaged.

For a roadmap, syllabus, or repository scaffold, check whether an available skill plans learning and use that instead; if there is none, say that this skill writes chapters and offer a short ordered outline in chat. For a quick answer or a few-sentence explanation in chat, just answer.

## Outcome

A module the learner reads through and comes out able to do what the learning goal says. These requirements are firm. Everything else in this skill and its references (layouts, headings, unit sizes, techniques) is a default you may adapt or skip when another approach serves the learner better.

1. **A known topic and learning goal:** what the learner should be able to do afterward.
2. **One connected article.** It opens on a concrete scene or problem, each section picks up a question the previous one left open, and examples, analogies, and short stories carry every idea. A stub's headings, tier levels, and topic list say what to cover and how deep; they never become the chapter's outline. The exceptions are listed in step 4.
3. **Practice that proves the goal,** for a practical goal or any article chapter. That means one demonstrated application with the reasoning exposed, one meaningfully different case for the learner to attempt (with the setup it needs), and a way for the learner to assess their result. For an "explain why" goal, the different case is a new situation to predict and explain.
4. **Honesty.** Never claim research, code execution, measurements, or learner progress that didn't happen, and label illustrative or hypothetical material as such. Examples, code, and expected outputs don't need to be run while authoring: write them from established knowledge, and say so where it matters ("expected output, not run here"). Run something only when the user asks or a consequential claim depends on it.
5. **Preservation.** Keep the learner's notes, answers, progress, and metadata unless changing them is the task. Moving a learner's note word for word out of a placeholder section into `My notes` counts as preserving it.

## Audience, depth, and coverage

These rules are defined here only; references point back to them.

- **Default audience:** unless the request or brief says otherwise, a curious 15-year-old new to the topic. Use respectful, familiar language without making the content childish or shallow. Explain unfamiliar terms, notation, and essential prerequisites, and don't assume workplace experience or specialist background.
- **Default depth:** one chapter climbs from first contact to the ideas an experienced practitioner relies on: how the thing works inside, what it costs, where it breaks, and the judgment calls experts make. A brief's depth line, its levels, or the user's request override this in either direction. When a brief lists levels (such as Junior and Senior), the article climbs through all of them, in order.
- **Coverage (80/20):** select roughly the 20 to 25 percent of the topic's concepts that give a learner 80 to 90 percent of working understanding. Teach their prerequisites fully, and teach each selected concept thoroughly, from basic use to advanced behaviour. Leave out the long tail (rare features, exotic edge cases, trivia) unless it prevents a real misunderstanding; a short "where to go next" passage near the end can name it. Never omit explicitly requested coverage. The percentages guide selection; don't count concepts to hit them.

## Workflow

### 1. Establish the assignment

Read the target stub if it exists, plus the surrounding brief or conversation. Its purpose, topics, depth, prerequisites, and levels are the assignment: they say what to cover and how deep, not which headings to write.

- If the stub is missing, empty, or only placeholders, use the topic and goal from the conversation or brief. A missing file alone is no reason to ask.
- If the topic or learning goal is still missing, ask only for that: what should the chapter cover, and what should the learner be able to do afterward? A topic-only title doesn't establish the goal, but an everyday-language goal is fine. Don't draft until it is answered.
- If the brief conflicts with the request, follow the request. When the scope is authorized, update the brief and plan so they don't contradict each other; if the conflict can't be resolved, ask which should win.

Infer incidental choices. Ask about other details only when they would materially change the result. Load [file-types.md](references/file-types.md) for scaffolded or assessment files, and [domains.md](references/domains.md) when domain-specific evidence or examples matter.

### 2. Map the coverage

Make a compact internal map: the capability the learner should gain, their assumed starting knowledge, the central concepts in prerequisite order from beginner to advanced, essential prerequisites and adjacent topics, a practical application, and important limitations. Apply the depth and coverage rules above. The map doesn't become the chapter's headings.

For a complete module, read [article-example.md](references/article-example.md): a scaffolded stub turned into the target kind of article. For a narrow concept that fits one short story, [chapter-example.md](references/chapter-example.md) shows the single-story variant. For a technical chapter with runnable examples, also read [sql-window-functions-example.md](references/sql-window-functions-example.md), which shows how to present code, results, and boundary cases. Use [structure.md](references/structure.md) when organizing long or scaffolded material. These show choices; they are not templates.

### 3. Check the facts that need checking

Research when the user asks for it, or when currency, uncertainty, attribution, or stakes make verification necessary. Stable explanations can rely on established knowledge and the provided material. Prefer primary sources for APIs, versions, standards, exam formats, and benchmarks, and cite what you actually consulted. If verification isn't available, narrow or qualify the claim, carry on with what can be supported, and list the unverified claim in the final report.

### 4. Plan the article

A reader keeps going when the next paragraph answers a question they now care about. Before drafting, write a short internal plan:

- **Hook:** a concrete scene, problem, or surprising result that the topic explains, with something at stake for someone the reader can picture.
- **Climb:** the ideas from the coverage map in prerequisite order, grouped into a few stages the reader can feel themselves climbing, such as using it, how it works inside, and what experts watch for. When the brief lists levels, the stages follow them.
- **Carriers:** for each idea, a concrete example the reader can see or run, plus at least one analogy, short story, real-world anecdote, or surprising result. Vary the kind from section to section, and note where each analogy stops working.
- **Thread (optional):** a recurring person, project, or running example can tie the article together, or separate ideas can get their own short stories. Either way, each section starts from a question the previous one left open.
- **Guesses:** at least two places, and about one per stage in a long article, where the reader predicts an outcome before it is revealed.
- **Ending:** return to the hook, now resolved, and show what the reader can do.
- **Timeline:** for each story, when each scene happens. Everything a person does or sees must be possible at that time: they can't measure in June and December during one afternoon, or read a statement for an account they haven't opened yet. Use a calculation, someone else's record, or a scene clearly set later instead. Work out every value a person observes before writing it.

Choose situations where people really meet the problem. If an idea has no carrier, find one or cut the idea; don't park it in a detached definition section.

The article is the default for complete chapters, `learning.md`, and rewrites of a dull chapter. Don't force it on reference pages, very short explanations, or a request for another format. Assessment and activity files (`examples.md`, `practice.md`, `quizzies.md`, `interview.md`) follow the scaffold rules in step 5. For experienced readers, keep the voice and the stories but skip the basics they already know.

### 5. Draft

Read [article-example.md](references/article-example.md) first if you haven't. Take its moves, not its topic, stories, headings, or sentences.

- **Open inside a moment.** The first lines show a scene or problem as the trouble appears. No "In this chapter you will learn", "Imagine", definition, or background first; the promise is the question the scene raises.
- **Talk to the reader.** Write like a knowledgeable friend's blog post: second person, contractions, short paragraphs, plain words, and the occasional aside or light joke where it comes naturally. Prefer connected prose; use lists for steps or genuinely parallel items and tables for comparisons. No hype, no filler.
- **Carry every idea.** Each idea arrives with a concrete example and an analogy, story, or surprise that makes it stick. A second example earns its place when it shows a new angle or a different setting.
- **Ask before telling.** At the planned guesses, ask the reader what will happen, then answer in the next paragraph.
- **Show, then name.** Let the reader see the thing happen, then give it its term. Introduce each formula, function, or piece of notation when it is needed.
- **Headings are signposts,** written as the reader's question or as what happens next ("Why append is almost always fast", "The copy that wasn't a copy"). Never use labels such as "Core concepts", "Summary", "Junior", or the stub's tier and topic names.
- **Mark the climb.** When the article moves to a harder stage, say so in a sentence ("You can use these without thinking now. Time to look under the hood.").
- **Keep stories true.** Invented people and numbers are fine; invented facts about how the world works are not. A real place, date, or product brings real facts with it: include only figures the explanation needs and that you are sure of, and never reuse one place's figure for another. Say once, briefly, that invented people and scenarios are invented. Put verification caveats in one short closing note or the report, not between story sentences.
- **End with the hook resolved,** showing what the reader can now do, with at most two or three sentences to carry away. No bulleted recap.

Build requirement 3 into the article. The demonstrated application is a section the reader works through with the reasoning exposed, and the independent attempt follows with a different condition. Say what the reader needs, roughly how long it takes, and the first move. Put the explained answer in a collapsible `<details>` block, or the project's own answer location, so it isn't visible before the attempt. Nothing before it may give the answer away: success criteria there say what a complete response contains ("a decision for each lookup and what it costs"), never which decision or value is right. If the user asked to withhold solutions, give success criteria or hints only.

For a long chapter, write incrementally. For existing material, use targeted edits unless the user asked for a rewrite. Keep a requested single-file deliverable intact.

**Scaffolded `learning.md`** (a stub with a chapter brief):

- Write the article directly under the H1 and breadcrumb, where the stub's writing prompt sits, and remove that prompt.
- Keep the `## Brief` heading after the article, because sibling files link to `learning.md#brief`. Fold its content, unchanged, into `<details><summary>What this chapter was asked to cover</summary>` so the reader meets the article first.
- An older stub has one `## <Tier>` section per level (such as `## Junior — …`) with a `Scope here:` line and a writing prompt. Treat its scope lines as part of the brief, then delete those sections and their prompts; tier names stay in the frontmatter only. Move any learner text found in them word for word under `## My notes` (create the heading after the brief if it is missing), with a line saying which section it came from.
- Keep `## My notes` and `## Sources` with whatever the learner wrote. List under Sources only what you actually consulted; otherwise leave its prompt.

**Scaffolded activity files** (`examples.md`, `practice.md`, and the other slot files):

- Open with a short conversational paragraph that connects the file to the chapter: what these examples show, or why these tasks matter.
- Keep each item's numbered heading (`## Example 2`, `## Task 2`) so the learner and sibling chapters can find it, and add a descriptive title after it, such as `## Task 2: The budget that doubled overnight`. Leave an item the learner has already worked on exactly as it is, heading included.
- Fill the content fields in the article's voice. A task is a small scene with a reason to do it, not a bare instruction. In `examples.md`, the content fields (such as Source, Why it works, What to take from it) may become connected prose that covers all of them.
- Keep the learner fields (such as My annotation, What I actually did, What broke) and the `Task`, `Tier`, and `What done looks like` labels, empty or as the learner left them. A "What done looks like" line must not state the expected result.
- Keep model answers inside the project where the learner can find them, clearly separated from the task and laid out like the sibling files.

When a file's requested content is complete, change `status: todo` to `status: drafted`. Leave any other status, such as `learning`, exactly as it is, because it records the learner's progress, and never set mastery. Keep the frontmatter keys and the navigation footer below the last `---` unchanged.

[pedagogy.md](references/pedagogy.md), [voice.md](references/voice.md), and [examples.md](references/examples.md) offer further techniques.

### 6. Review and repair

Reread the draft as the learner, and fix anything that fails:

- A scene or problem appears within the first two paragraphs and is resolved at the end.
- Each section picks up a question the previous one left open, and the headings read as questions or events, with no tier names or textbook labels.
- Every idea arrives with an example and an analogy, story, or surprise.
- The article climbs to the depth the brief or the default asks for, and asks the reader to guess at least twice.
- It sounds like a person talking to the reader, not a manual.
- Every number recomputes, and every story detail agrees with the others and with how the world works. List each story's scenes with their times: could every event happen in that order?
- Cover the answer block: the text above it can't be copied to pass the attempt.
- Trace the learner's path from the explanation to the independent attempt: they can follow it using only the chapter and established prior knowledge, and they can assess their result.

Repair missing steps, unexplained vocabulary, broken prerequisite order, and generic headings. [checklist.md](references/checklist.md) has further prompts for coverage, evidence, and particular file types.

Then trim padding: repetition, throat-clearing, generic caveats, and examples that repeat an earlier one without a new angle. Keep the requested coverage, any example, analogy, or story that adds a new angle, and the transitions that carry the reader from one idea to the next. Length alone is never a reason to cut. If a defect can't be fixed with the available information, record it for the report rather than reworking indefinitely.

### 7. Deliver and report

Deliver in the requested format and location. For a file-based standalone chapter with no filename given, use `<topic-slug>.md`. Report briefly what was written or changed and where, plus any unverified claims, deliberately deferred coverage, and defects left from step 6.

If the work can't proceed (the goal is still unknown after asking, the target file can't be written, or the scope is too large to finish meaningfully), report what is blocked, what was completed, and the input needed. Don't deliver a partial chapter as if it were complete.
