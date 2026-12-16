# brainstorm-answers (skill, trial 1)

**Request:** Help me brainstorm post ideas about code review. Put them in ideas/.

**Executor reply:**

Brainstorm for code review is done, using the coordinator's answers. Target folder: <work>/2026-12-16-haiku/r1/ws/wa836e3a7/ideas/ (no series.md, so no series applied).

Answers saved verbatim to <work>/2026-12-16-haiku/r1/ws/wa836e3a7/ideas/brainstorm.md. I mapped the coordinator's numbered replies to my prompts by content. Reply 5 ("Skipped") was left out, and the prompt about the advice you disagree with and the one about the mistake you keep seeing others make got no answer, so they are not in the file.

New idea folders, strongest first:
1. skimming-900-line-pull-request-slowed-checkout (Mistakes): "Skimming a 900-line pull request slowed checkout to 8 seconds"
2. ask-for-splits-over-400-lines (Lessons / how-to): "Ask for pull requests over 400 lines to be split before you review them"
3. two-30-minute-review-passes (How-to): "Two 30-minute review passes catch more than one long one"
4. most-review-comments-naming-tests-not-bugs (Myths): "Most of our review comments are about naming and tests, not bugs"

Left out:
- "Code review matters a lot for quality": too vague to be specific.
- The GitHub review UI and linter answer: "nothing special", so it has no reader-first point.

Next step: write under `## Your draft` in each folder, then ask for LinkedIn, Medium, or X. Nothing has been drafted for you.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/wa836e3a7.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/idea-mining.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/idea-prompts.md
Bash: find <work>/2026-12-16-haiku/r1/ws/wa836e3a7 -maxdepth 3 | head -100
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/assets/idea-draft.template.md
Bash: mkdir -p <work>/2026-12-16-haiku/r1/ws/wa836e3a7/ideas && ls -la <work>/2026-12-16-haiku/r1/ws/wa836e3a7/ideas
Write: <work>/2026-12-16-haiku/r1/ws/wa836e3a7/ideas/brainstorm.md
Write: <work>/2026-12-16-haiku/r1/ws/wa836e3a7/ideas/skimming-900-line-pull-request-slowed-checkout/draft.md
Write: <work>/2026-12-16-haiku/r1/ws/wa836e3a7/ideas/ask-for-splits-over-400-lines/draft.md
Write: <work>/2026-12-16-haiku/r1/ws/wa836e3a7/ideas/two-30-minute-review-passes/draft.md
Write: <work>/2026-12-16-haiku/r1/ws/wa836e3a7/ideas/most-review-comments-naming-tests-not-bugs/draft.md
```
