---
name: author-chapter
description: Writes or revises substantial teaching material such as chapters, tutorials, guides, and learning modules, or fills learning-repository stubs, adapting depth and format to the learner. Use when asked to write, expand, or rework teaching content a learner will read and work through. Not for roadmaps, syllabi, or repository scaffolding; use create-learning-repo for those.
---

# Author Chapter

Turn a small note or brief into a complete learning chapter that helps the reader understand, explain, and practically use the topic. Completeness is relative to the learning goal, not every possible related subject. Match explicit requests for another audience, format, or depth; a short introduction need not promise expertise.

## Scope

Use this skill for teaching material a learner will read and work through. If the user wants a roadmap, syllabus, or repository scaffold, load the `create-learning-repo` skill instead. If the user wants a quick answer or a few-sentence explanation in chat, answer directly without this workflow.

## Required for a complete module

These are completion requirements, not style preferences. Everything else in this skill and its references (layouts, unit sizes, headings, individual techniques) is a default you may adapt or skip when another approach better serves the task.

1. A known topic and learning goal: what the learner should be able to do afterward.
2. An internal coverage map built before drafting (step 2).
3. For a practical goal: one demonstrated application with the reasoning exposed, one meaningfully different case for the learner to attempt with the setup it needs, and a way for the learner to assess their result.
4. Honesty: never claim research, code execution, measurements, or learner progress that did not happen; label illustrative and hypothetical material as such. Examples, code, and expected outputs do not need to be executed or validated while authoring; write them from established knowledge, and say so where it matters to the reader (for example, "expected output, not run here"). Run something only when the user asks or a consequential claim depends on it.
5. Preservation: keep the learner's existing notes, answers, progress, and metadata unless changing them is part of the task.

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

When authoring a complete module from a note or stub, read one calibration example: [chapter-example.md](references/chapter-example.md) for a compact conceptual chapter, or [sql-window-functions-example.md](references/sql-window-functions-example.md) for a technical chapter with runnable examples and boundary cases. Use [structure.md](references/structure.md) when organizing long or scaffolded material. These references show coverage choices; they are not templates.

Done when every item in the map is either planned for the chapter or deliberately deferred.

### 3. Check the facts that need checking

Research when the user requests it or when currency, uncertainty, attribution, or stakes make verification necessary. Stable explanations can use established knowledge and provided material.

Prefer primary sources for APIs, versions, standards, exam formats, benchmarks, and other changing or consequential claims. Cite what was actually consulted near the claim or in a sources section. If verification is unavailable, narrow or qualify the affected claim, continue with what can be supported, and list the unverified claim in the final report.

Done when each consequential claim is verified, qualified, or recorded as unverified.

### 4. Draft

Default to the flow of a well-written explanatory blog post: a meaningful opening, connected reasoning, topic-specific headings, and examples placed where they answer the reader's next question. Write in a single pass for a short piece, incrementally for a long chapter, or with targeted edits for existing material. [pedagogy.md](references/pedagogy.md), [voice.md](references/voice.md), and [examples.md](references/examples.md) offer techniques and calibration; pedagogy.md covers openings that earn attention, unit shapes that make a method feel necessary, and practice that is easy to start.

Build in requirement 3: the demonstrated application, the different case to attempt, its setup, and its feedback (explained answer, expected behavior, success criteria, or troubleshooting). If the user asked to withhold solutions, use non-spoiling success criteria or hints. Motivation, misconceptions, trade-offs, and recall questions belong where they teach something, not in every unit.

A unit of roughly five minutes suits short study sessions, but unit counts and reading times are not limits. For a broad assignment, use sections, navigation, or multiple files. Keep a requested single-file deliverable intact.

For a scaffold, replace instructional placeholders with content, preserve learner answer and reflection fields, and put requested model answers in clearly separate sections. Set a previously unfinished file to `status: drafted` when the requested content is complete; never reset existing progress or set mastery.

Done when every planned item from the coverage map is in the draft.

### 5. Review and repair

Check the draft against the five requirements and the coverage map. Trace the learner's path from the explanation to the independent attempt: can they follow it using only the chapter and established prior knowledge, and can they assess their result? Repair missing steps, unexplained vocabulary, broken prerequisite order, and generic headings that expose the authoring checklist. Use the relevant prompts in [checklist.md](references/checklist.md); formatting preferences are not completion gates.

Then cut: for each section, example, or caveat, would removing it materially reduce the learner's ability to understand, apply, or correctly judge the topic? If not, cut or shorten it, keeping requested coverage and repetition that provides needed practice.

Make at most two review-and-repair passes. Done when the requirements hold, or when a remaining defect cannot be fixed with available information; record that defect for the report.

### 6. Deliver and report

Deliver in the requested format and location. For a file-based standalone chapter without a specified filename, use `<topic-slug>.md`. Report briefly:

- what was written or changed, and where;
- unverified claims, coverage deliberately deferred, and any defect left from step 5.

If the work cannot proceed (the goal is still unknown after asking, the target file cannot be written, or the scope is too large to finish meaningfully), stop and report what is blocked, what was completed, and the decision or input needed. Do not deliver a partial chapter as if it were complete.
