# Structure options

Choose an order that follows the learner's questions and dependencies. A complete chapter follows the article shape in `SKILL.md` steps 4 and 5. The outline below is for material that is not an article, such as a reference page or problem set; do not use its labels as chapter headings.

```markdown
# <Chapter>

Opening takeaway or motivating problem.

## Core concepts
### <A manageable unit>
### <Another unit>

## Deeper applications
## Practice or recall
## Sources and further reading
```

A contents list helps long documents. A glossary helps vocabulary-heavy ones. In a chapter of more than about three units, a one-line route near the top ("three steps: X, then Y, then you try Z") and short progress cues at transitions ("one more case before your turn") show the learner how far they have come and how much is left; motivation tends to rise as the end comes into view. A short piece needs neither. A core/deeper split helps when some material can be postponed, but there is no fixed core percentage. Reading-time estimates are optional and approximate.

## Units

A unit should leave the reader with a usable idea. Roughly five minutes is one useful target, not a cap or minimum. Choose boundaries around understanding rather than word counts. Recap prerequisite ideas enough for someone returning after a break without repeatedly reteaching them.

Consider these prompts where useful:

- Why does this matter, and what problem does it solve? What will the learner be able to do with it?
- What is the idea, in terms this reader understands?
- What example makes the mechanism visible?
- What misconception or boundary case could mislead the reader?
- What alternatives or trade-offs affect a real decision?
- What question or task would show understanding?

These are teaching prompts, not six mandatory fields. Combine them, use them as headings, or omit those that add no value. A definition or a worked proof need not invent a trade-off to qualify as a unit.

## Progression and scaffolds

Tier names (Junior, Senior, and so on) are a depth target: the article climbs through the levels the assignment requests, in order, and the tier names stay in frontmatter and trackers, never in headings. A tier list is context, not a demand to teach every topic to the highest level. Standalone material may use domain-appropriate stages or no named ladder.

For scaffolded material, preserve useful briefs, metadata, learner notes, and navigation, and follow the scaffold rules in `SKILL.md` step 5: the article replaces the stub's placeholders and tier sections, and the brief folds away below it. If scope changes are authorized, update the relevant brief and plan together rather than maintaining contradictory instructions.

Across chapters in one repository, consistency lowers friction: keep the recurring mechanics the sibling chapters already use (item numbering and field labels in activity files, where hints and answers sit, how navigation works) so the learner does not relearn the layout each time. Do not copy a sibling's section outline; each article's headings come from its own story and ideas. Vary the opening too: glance at the first paragraph of neighbouring chapters and choose a different kind of opening (see pedagogy.md) so the series does not start every chapter the same way.

## Examples, visuals, and code

Choose prose, tables, diagrams, code, or interactive material according to what the reader needs to understand. Explain enough context to interpret a visual. Tables can compare options and summarize short reasoning; use prose when an argument needs more room.

Code can be a complete runnable example, an excerpt, or pseudocode; identify which it is. Supply setup and expected behavior where needed, and distinguish expected output from output actually observed. Do not imply that code was executed unless it was.
