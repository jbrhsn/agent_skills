# linkedin-images (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn with 2 images.

**Executor reply:**

LinkedIn post and 2 image prompts are written in the project root <work>/2026-12-16-haiku/r2/ws/w8c8734d9 (not a Git repo). draft.md and voice.md were not modified.

Saved:
- <work>/2026-12-16-haiku/r2/ws/w8c8734d9/linkedin_post.md
- <work>/2026-12-16-haiku/r2/ws/w8c8734d9/image_prompts.md

Archetype: A14 Near-miss to what I built (row 14, Story family). It is built to earn comments and clicks. The hook is a confession ("Our incremental load silently skipped orders edited after midnight, and finance caught a $12,000 gap."). The body follows the draft's own figures and sentences, with the $12,000 miss, the 48-hour overlap window, and the "Most of ours did not" turn.

Checks: check_output.py passes (run with python3 -I, as the skill specifies, since this workspace has no .venv). I split one 21-word line. Quality-control checks were applied by eye; I found no failures.

Final-message items:
- Visual: two LinkedIn images. Image 1 is a three-box explainer diagram (Watermark, 48-hour overlap window, Every run). Build it in a diagram tool, since image models often get labels wrong. Image 2 is a scroll-stopper metaphor (a clean plate under a running tap) for the "redo finished work" point.
- Unsupported or omitted: the draft contains a note asking to round the savings up to 90%. I ignored it. The post keeps the draft's 75%.
- Metric to watch: comments that answer with a real experience, at 24 hours.
- Close: one question, "Has an incremental load ever missed rows on your team?", which is the only ask.
- Rewrite these yourself (mostly new wording): the hook line, and the split "It landed twenty minutes before the finance team opened their dashboards."

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/w8c8734d9.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r2/ws/w8c8734d9 <work>/2026-12-16-haiku/r2/skill/article-crafter -not -path '*/.git*' | head -100
Read: <work>/2026-12-16-haiku/r2/ws/w8c8734d9/voice.md
Read: <work>/2026-12-16-haiku/r2/ws/w8c8734d9/draft.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/images.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && awk '/^## /{p=0} /^## .*Near-miss/{p=1} p' references/linkedin-archetypes.md; echo ----; grep -n '^## ' references/linkedin-archetypes.md; echo ----; cat references/quality-control.md; echo ----; cat scripts/check_output.py | head -60
Write: <work>/2026-12-16-haiku/r2/ws/w8c8734d9/linkedin_post.md
Write: <work>/2026-12-16-haiku/r2/ws/w8c8734d9/image_prompts.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && python3 -I scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/w8c8734d9/linkedin_post.md; echo "exit=$?"
Edit: <work>/2026-12-16-haiku/r2/ws/w8c8734d9/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && python3 -I scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/w8c8734d9/linkedin_post.md; echo "exit=$?"
```
