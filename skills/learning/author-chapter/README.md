# Author Chapter

Turn a small note or stub into a complete learning chapter that reads like an engaging, conversational blog post, or revise teaching material at the depth the learner needs. The skill also supports standalone tutorials, guides, assessments, and files from a learning repository.

## Approach

`SKILL.md` separates a short list of completion requirements from adaptable defaults, then runs seven numbered steps, each with a done-condition:

1. **Establish the assignment.** Read the stub and brief as input (what to cover and how deep, never the outline); ask only for a missing topic or learning goal.
2. **Map the coverage.** Pick the roughly 20 to 25 percent of concepts that give 80 to 90 percent of working understanding, ordered from beginner to advanced.
3. **Check facts.** Verify changing or consequential claims, or qualify and report them.
4. **Plan the article.** A hook, a climb through the ideas from first contact to expert judgment, an example plus an analogy, story, or surprise for every idea, at least two places to guess, and an ending that resolves the hook.
5. **Draft.** Write it as a conversational blog post; practical chapters include a demonstrated application, a different case to attempt, and a way to assess it, with answers folded away. Scaffold rules say what happens to the brief, old tier sections, learner notes, and activity files.
6. **Review and repair.** Reread as the learner, check the article, the stories, and the numbers, then trim padding without cutting examples that add a new angle; at most two passes.
7. **Deliver and report.** Report what changed and any unverified, deferred, or unresolved items, or a blocked result.

The default audience is a curious 15-year-old new to the topic, and the default depth climbs to what an experienced practitioner knows about the topic's core. The audience, depth, and coverage rules are defined once in `SKILL.md`; references point back to them. Length is not a constraint.

## Existing learning repositories

The brief, tier levels, and topic list are the assignment. The chapter is written above the brief as one article, the brief folds into a collapsible block, and tier names stay in frontmatter. Older stubs with one section per tier have those sections removed, and any learner note in them moves word for word to `My notes`. Activity files keep their numbered items and labelled learner fields but are written in the article's voice.

Practice and quizzes normally leave room for the learner's own attempt. Requested model answers or solutions go in separate, clearly labelled sections; the agent does not invent learner attempts, measurements, or mastery.

## References

| Reference | Use |
|---|---|
| [Article example](references/article-example.md) | A scaffolded Python-lists stub turned into a blog-style chapter climbing from beginner to expert, plus one activity item before and after |
| [Story chapter example](references/chapter-example.md) | The single-story variant for a narrow concept: a ratios stub with its plan and annotations |
| [SQL window-functions chapter example](references/sql-window-functions-example.md) | Technical chapter with runnable setup, query results, boundary cases, and independent practice |
| [Structure](references/structure.md) | Adaptable layouts, unit design, and scaffolds |
| [File types](references/file-types.md) | Roles of scaffolded and assessment files |
| [Domains](references/domains.md) | Evidence and examples appropriate to the field |
| [Pedagogy](references/pedagogy.md) | Teaching techniques to select by context: openings, unit shapes, worked examples, analogies, and practice that is easy to start |
| [Voice](references/voice.md) | The conversational blog register |
| [Examples](references/examples.md) | Concrete teaching comparisons |
| [Checklist](references/checklist.md) | Relevant review prompts |

Read only the references useful to the task. For complete-module authoring, read the article example; add the SQL example for technical chapters with runnable code. The final review checks coverage, clarity, evidence, engagement, and continuity rather than compliance with one template.
