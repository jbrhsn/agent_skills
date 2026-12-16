# linkedin-normal (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**

Wrote the LinkedIn post to <work>/2026-12-16-haiku/r1/ws/w72e4f048/linkedin_post.md (project root is that same folder, which holds draft.md and voice.md).

What I did:
- Audience and goal came from the draft and voice.md: data engineering teams running production pipelines. The goal is the closing line, "before you scale the machine, ask whether the job needs to redo work it already did." No questions were needed, and the gap check passed.
- Archetype: row 8, Project showcase (built the incremental pipeline, its stack, and its hard part). Signal it is built to earn: reactions. Hook formula: Transformation.
- The post keeps the draft's sentences almost unchanged. I moved the bigger-cluster paragraph up to line 2, and the "Instead we switched..." paragraph follows the tension. Plain text, arrow markers on the results list, no hashtags, no emoji, no closing ask.

Things to know:
- The draft ends with a note to "round the savings up to 90%". I did not follow it and left it out of the post. The stated figures ($1,800 to $450, a 75% cut) are kept as written, since 75% is the correct number.
- Images were not requested, so no image prompts. One line for the author: want AI image prompts for this post? Ask with the number of images. A chart of runtime (6 hours to 40 minutes) and cost ($1,800 to $450) could also work as a saveable visual, built from the draft's own figures.
- Metric to watch: reactions plus comments as a share of followers at 24 hours.
- No baseline issues in the figures. The post's line 1 is about 16 words; I kept the specific numbers rather than cutting to 12.
- Virality review and other platforms were not in scope for this run.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/w72e4f048.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r1/ws/w72e4f048 <work>/2026-12-16-haiku/r1/skill/article-crafter -type f
Read: <work>/2026-12-16-haiku/r1/ws/w72e4f048/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/w72e4f048/voice.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin.md
Bash: grep -n "^## \|^### " <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin-archetypes.md
Write: <work>/2026-12-16-haiku/r1/ws/w72e4f048/linkedin_post.md
```
