# brainstorm-answers (skill, trial 1)

**Request:** Help me brainstorm post ideas about code review. Put them in ideas/.

**Executor reply:**

Brainstorm mining for code review is done. Target folder: <work>/2026-12-16-haiku/r2/ws/w5755c4b8/ideas/ (inside the project folder). No series.md, so no series line or numbering. The check_output.py run passes on all three scaffolds.

Saved answers: <work>/2026-12-16-haiku/r2/ws/w5755c4b8/ideas/brainstorm.md. I saved the coordinator's answers verbatim. Item 5 (skipped) is left out. Items 3, 4 and 6 did not match any prompt I actually asked, so I filed them under the closest bank prompt wording ("Which tools do you use...", "What do people believe about code review...", "What frustrates you most..."). Please confirm that mapping. Item 6 ("Code review matters a lot for quality") is generic and did not yield an idea.

New idea folders, strongest first:
1. skimming-900-line-review-slowed-checkout/draft.md. Title: "Skimming a 900-line review slowed checkout to 8 seconds." Category: Mistakes. The cost and the fix are part of the same event, so they are one idea.
2. two-30-minute-review-passes/draft.md. Title: "Two 30-minute review passes find more than one long one." Category: Lessons.
3. most-review-comments-naming-tests-not-bugs/draft.md. Title: "Most of our review comments are about naming and tests, not bugs." Category: Myths.

Left out: the tools answer ("GitHub review UI and a linter. Nothing special.") has no point to make. The generic quality line fails the traceable and specific tests.

Next step: write under "## Your draft" in each folder, then ask for LinkedIn, Medium, or X.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/w5755c4b8.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/idea-mining.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/idea-prompts.md
Bash: ls -la <work>/2026-12-16-haiku/r2/ws/w5755c4b8
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/assets/idea-draft.template.md
Bash: ls <work>/2026-12-16-haiku/r2/skill/article-crafter/scripts/ && sed -n '1,200p' <work>/2026-12-16-haiku/r2/skill/article-crafter/scripts/check_output.py
Bash: mkdir -p <work>/2026-12-16-haiku/r2/ws/w5755c4b8/ideas/skimming-900-line-review-slowed-checkout <work>/2026-12-16-haiku/r2/ws/w5755c4b8/ideas/two-30-minute-review-passes <work>/2026-12-16-haiku/r2/ws/w5755c4b8/ideas/most-review-comments-naming-tests-not-bugs
Write: <work>/2026-12-16-haiku/r2/ws/w5755c4b8/ideas/brainstorm.md
Write: <work>/2026-12-16-haiku/r2/ws/w5755c4b8/ideas/skimming-900-line-review-slowed-checkout/draft.md
Write: <work>/2026-12-16-haiku/r2/ws/w5755c4b8/ideas/two-30-minute-review-passes/draft.md
Write: <work>/2026-12-16-haiku/r2/ws/w5755c4b8/ideas/most-review-comments-naming-tests-not-bugs/draft.md
Bash: cd <work>/2026-12-16-haiku/r2/ws/w5755c4b8/ideas && python3 <work>/2026-12-16-haiku/r2/skill/article-crafter/scripts/check_output.py skimming-900-line-review-slowed-checkout/draft.md two-30-minute-review-passes/draft.md most-review-comments-naming-tests-not-bugs/draft.md; echo "exit $?"; ls -R <work>/2026-12-16-haiku/r2/ws/w5755c4b8/ideas
Edit: <work>/2026-12-16-haiku/r2/ws/w5755c4b8/ideas/skimming-900-line-review-slowed-checkout/draft.md
Bash: cd <work>/2026-12-16-haiku/r2/ws/w5755c4b8/ideas && python3 <work>/2026-12-16-haiku/r2/skill/article-crafter/scripts/check_output.py skimming-900-line-review-slowed-checkout/draft.md two-30-minute-review-passes/draft.md most-review-comments-naming-tests-not-bugs/draft.md; echo "exit $?"
```
