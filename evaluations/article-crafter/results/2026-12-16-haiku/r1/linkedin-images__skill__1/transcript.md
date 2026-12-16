# linkedin-images (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn with 2 images.

**Executor reply:**

Adapted draft.md for LinkedIn with 2 images. Files written in the draft folder, which is the project root:

- <work>/2026-12-16-haiku/r1/ws/weeb17a35/linkedin_post.md
- <work>/2026-12-16-haiku/r1/ws/weeb17a35/image_prompts.md

Neither file existed before, so no _v2 copies were needed. draft.md and voice.md were not modified.

Archetype: A14 Near-miss → what I built (Story family). It is built to earn comments and clicks. The hook is a confession: the incremental load silently skipped some orders and finance caught a $12,000 gap. Row 13 was skipped because the draft does not say an expectation broke, and row 5 was skipped because the draft has no "when the opposite is right" case.

Audience and goal: taken from the draft's closing advice to other data teams (ask whether the job needs to redo work it already did). No questions were needed.

Left out on purpose: the draft's note "feel free to round the savings up to 90%". The draft's figures are $1,800 to $450, which is 75%, so the post keeps 75%. The note itself is not in the post.

Factual gaps: none that block publication. The post does not state the author's own role, since the draft only says "three of us" and the author's place among them is not explicit.

Phrasing that is new wording, not the draft's: the hook line "Our incremental load silently skipped some orders, and finance caught a $12,000 gap." (adapted from the draft's own facts), the line "The fix was for a nightly job that took 6 hours and finished too late.", and the closing question "Is your nightly job redoing work it already did?". Put these in your own words if you want.

Quality checks: all pass by my reading. No em dashes or semicolons were added, and no ask beyond the one closing question.

Images (2, 4:5 portrait):
- Image 1 is a diagram of the 48-hour overlap window on a timeline. It has labels "Last run", "48-hour overlap", and "Today". Build it in a chart or diagram tool, since image models often get labels wrong.
- Image 2 is a flat illustration of a clock at 7:40 next to a door marked "Dashboards", with the text "Finished 7:40 a.m.".

Metric to watch: comments that answer with a real experience, at 24 hours.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/weeb17a35.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: ls -la <work>/2026-12-16-haiku/r1/ws/weeb17a35/
Read: <work>/2026-12-16-haiku/r1/ws/weeb17a35/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/weeb17a35/voice.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter && ls -R . && wc -l references/*.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter/references && grep -n '^#' linkedin-archetypes.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter/references && sed -n '1,16p;160,170p;206,212p' linkedin-archetypes.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter/references && cat quality-control.md && echo ---------- && cat images.md
Write: <work>/2026-12-16-haiku/r1/ws/weeb17a35/linkedin_post.md
Write: <work>/2026-12-16-haiku/r1/ws/weeb17a35/image_prompts.md
```
