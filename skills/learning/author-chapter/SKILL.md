---
name: author-chapter
description: Writes or revises substantial teaching material such as chapters, tutorials, guides, and learning modules, or fills learning-repository stubs, adapting depth and format to the learner. Use when asked to write, expand, or rework teaching content a learner will read and work through. Not for roadmaps, syllabi, or repository scaffolding; use create-learning-repo for those.
---

# Author Chapter

Turn a small note or brief into a complete learning chapter that reads like a good story and leaves the reader able to understand, explain, and practically use the topic. Completeness is relative to the learning goal, not every possible related subject. Match explicit requests for another audience, format, or depth; a short introduction need not promise expertise.

## Scope

Use this skill for teaching material a learner will read and work through. If the user wants a roadmap, syllabus, or repository scaffold, load the `create-learning-repo` skill instead. If the user wants a quick answer or a few-sentence explanation in chat, answer directly without this workflow.

## Required for a complete module

These are completion requirements, not style preferences. Everything else in this skill and its references (layouts, unit sizes, headings, individual techniques) is a default you may adapt or skip when another approach better serves the task.

1. A known topic and learning goal: what the learner should be able to do afterward.
2. An internal coverage map built before drafting (step 2).
3. For a practical goal or any story chapter: one demonstrated application with the reasoning exposed, one meaningfully different case for the learner to attempt with the setup it needs, and a way for the learner to assess their result. An "explain why" goal counts: the different case is a new situation to predict and explain.
4. Honesty: never claim research, code execution, measurements, or learner progress that did not happen; label illustrative and hypothetical material as such. Examples, code, and expected outputs do not need to be executed or validated while authoring; write them from established knowledge, and say so where it matters to the reader (for example, "expected output, not run here"). Run something only when the user asks or a consequential claim depends on it.
5. Preservation: keep the learner's existing notes, answers, progress, and metadata unless changing them is part of the task.
6. Story: a chapter the learner reads through follows one person and one problem from the first line to the last (steps 4 and 5). The exceptions are listed in step 4.

This skill adds no approval gate or tool restriction; follow the environment's own rules.

## Audience and prioritization

These two rules are defined here only; references point back to them.

- **Default audience:** unless the request or brief says otherwise, write for a curious 15-year-old new to the topic. Use respectful, familiar language without making the content childish or shallow. Explain unfamiliar terms, notation, and essential prerequisites; do not assume workplace experience or specialist background.
- **80/20 prioritization:** give the most attention to the concepts and practical patterns that contribute most to the learner's stated goal, and teach their prerequisites fully. Include adjacent topics, extra examples, and edge cases only when they enable application or prevent a meaningful misunderstanding; otherwise omit them or give a brief further-reading pointer. Do not enforce a numerical split, omit explicitly requested coverage, or compress explanations until they become hard to follow.

## Workflow

### 1. Establish the assignment

Read the target stub if it exists and the relevant surrounding brief or conversation. Its purpose, topics, depth, prerequisites, and tier labels provide continuity.

- If the stub gives useful direction, combine it with the user's request to establish the topic and learning goal.
- If the stub is missing, empty, or only placeholders, use the topic and goal already supplied in the conversation or brief. A missing file alone is not a reason to ask.
- If the topic or learning goal is still missing, ask only for what is missing: what should the chapter cover, and what should the learner be able to do afterward? A topic-only title does not establish the goal. Accept an everyday-language goal. Do not draft until it is answered.
- If the brief is stale or conflicts with the request, follow the request; when the scope is authorized, update the affected brief and plan together so they do not contradict each other. If the conflict cannot be resolved from the request, ask which should win.

Infer incidental choices; ask about other missing details only when they would materially change the result. Load [file-types.md](references/file-types.md) for scaffolded or assessment files and [domains.md](references/domains.md) when domain-specific evidence or example choices matter.

Done when the topic, learning goal, audience, and deliverable location are known.

### 2. Map the coverage

Make a compact internal coverage map: the capability the learner should gain, their assumed starting knowledge, the central concepts or mechanism, essential prerequisites and adjacent topics, a practical application, and important limitations. Apply the 80/20 rule above to decide depth. The stub's headings do not bound the necessary teaching, and the map does not become the chapter's visible headings.

When authoring a complete module, read [chapter-example.md](references/chapter-example.md) for the story shape. For a technical chapter with runnable examples, also read [sql-window-functions-example.md](references/sql-window-functions-example.md) for how to present code, results, and boundary cases; take the narrative shape from the first example. Use [structure.md](references/structure.md) when organizing long or scaffolded material. These references show choices; they are not templates.

Done when every item in the map is either planned for the chapter or deliberately deferred.

### 3. Check the facts that need checking

Research when the user requests it or when currency, uncertainty, attribution, or stakes make verification necessary. Stable explanations can use established knowledge and provided material.

Prefer primary sources for APIs, versions, standards, exam formats, benchmarks, and other changing or consequential claims. Cite what was actually consulted near the claim or in a sources section. If verification is unavailable, narrow or qualify the affected claim, continue with what can be supported, and list the unverified claim in the final report.

Done when each consequential claim is verified, qualified, or recorded as unverified.

### 4. Plan the story

A reader keeps going when someone they can picture wants something, gets stuck, and finds out why. Before drafting a chapter, write a short internal plan:

- **Person and stakes:** one named person, where they are, what they want, and what goes wrong if they get it wrong.
- **Trouble:** a concrete event that the topic explains, such as a result that looks impossible or a plan that fails.
- **Turns:** one turn per idea on the coverage map, in prerequisite order. Each turn is: the person tries or notices something, that raises a question, the idea answers it, and the answer leads to the next difficulty.
- **Guesses:** at least two turns where the reader can predict the outcome before it is revealed.
- **Ending:** the person uses the ideas to deal with the opening trouble.
- **Timeline:** when each scene happens. Everything the person does or sees must be possible then: they cannot measure in June and December during one afternoon, or read a statement for an account they have not opened. Use a calculation, someone else's record, or a scene clearly set later instead. Any value the person observes must be what would really be observed; work it out before writing it.

Choose a situation where the person would really meet this problem. If an idea does not fit any turn, change the story or cut the idea; do not park it in a detached section.

The story is the default for complete chapters and for rewriting a dull one. Do not force it on reference pages, assessment files (`practice.md`, `quizzies.md`, `interview.md`), very short explanations, or a request for another format. For experienced readers, use a brief real-work incident as the thread and keep the prose lean.

Done when each item on the coverage map has a turn.

### 5. Draft

Read [chapter-example.md](references/chapter-example.md) first if you have not: it shows the story shape. Take its moves, not its person, plot, or sentences.

- **Open inside a moment.** The first lines show the person doing something when the trouble appears. No "In this chapter you will learn", "Imagine", definition, or background first; the promise is the person's question.
- **Stay with the person.** They appear in every section and their actions cause the next section. A name mentioned once at the start and dropped is not a story.
- **Ask before telling.** At the planned guesses, ask the reader what will happen, then answer in the following paragraph.
- **Show, then name.** Let the reader see the thing happen, then give it its term. Introduce each formula or piece of notation at the moment the person needs it.
- **Headings are turns in the story,** such as "The second jug tastes wrong", not labels such as "Core concepts", "The general formula", or "Summary".
- **Sound like a person telling it.** Short paragraphs, plain words, concrete detail, a little dialogue where it moves things along. Prefer prose to bullet lists and checklists. No hype.
- **Keep the story true.** Invented people and numbers are fine; invented facts about how the world works are not. A real place, date, or product brings real facts with it (its latitude, its sunrise time): include only the figures the explanation needs and you are sure of, and never reuse one place's figure for another. Say once, briefly, that the scenario is invented. Put verification caveats in one short closing note or the report, not between story sentences.
- **End with the person,** showing what they can now do, with at most two or three sentences of what to carry away. No bulleted recap.

Build in requirement 3 as part of the story: the demonstrated application is a turn the person works through, and the independent attempt is the next episode, with a different condition. Say what the reader needs, roughly how long it takes, and the first move. Put the explained answer in a collapsible `<details>` block, or the project's own answer location, so it is not visible before the attempt. Nothing before it may give the answer away: success criteria there say what a complete response contains ("a decision for each lookup and what it costs"), never which decision or value is right. If the user asked to withhold solutions, give success criteria or hints only.

For a long chapter, write incrementally; for existing material, use targeted edits unless the user asked for a rewrite. A unit of roughly five minutes suits short study sessions, but it is not a limit. Keep a requested single-file deliverable intact.

For a scaffold, replace instructional placeholders with content, preserve learner answer and reflection fields, and keep model answers inside the project where the learner can find them, clearly separated from the task and following the sibling files' layout. A task's success line ("What done looks like") must not state the expected result. When the requested content is complete, change `status: todo` to `status: drafted`. Leave any other status, such as `learning`, exactly as it is, because it records the learner's progress; never set mastery.

[pedagogy.md](references/pedagogy.md), [voice.md](references/voice.md), and [examples.md](references/examples.md) offer further techniques.

Done when every planned turn is in the draft.

### 6. Review and repair

Reread the draft as the learner and fix each of these if the answer is no. Is the person still there in the middle and at the end? Is the reader asked to guess at least twice before an answer? Do the headings read as events in the story? Does every number recompute, and does every story detail agree with the others and with how the world works? List the scenes with when each happens: could every event happen in that order? Cover the answer block: can the text above it be copied to pass the attempt?

Then check the draft against the requirements and the coverage map. Trace the learner's path from the explanation to the independent attempt: can they follow it using only the chapter and established prior knowledge, and can they assess their result? Repair missing steps, unexplained vocabulary, broken prerequisite order, and generic headings that expose the authoring checklist. Use the relevant prompts in [checklist.md](references/checklist.md); formatting preferences are not completion gates.

Then cut: for each section, example, or caveat, would removing it materially reduce the learner's ability to understand, apply, or correctly judge the topic? If not, cut or shorten it, keeping requested coverage, repetition that provides needed practice, and the story moments that carry the reader from one idea to the next.

Make at most two review-and-repair passes. Done when the requirements hold, or when a remaining defect cannot be fixed with available information; record that defect for the report.

### 7. Deliver and report

Deliver in the requested format and location. For a file-based standalone chapter without a specified filename, use `<topic-slug>.md`. Report briefly:

- what was written or changed, and where;
- unverified claims, coverage deliberately deferred, and any defect left from step 6.

If the work cannot proceed (the goal is still unknown after asking, the target file cannot be written, or the scope is too large to finish meaningfully), stop and report what is blocked, what was completed, and the decision or input needed. Do not deliver a partial chapter as if it were complete.
