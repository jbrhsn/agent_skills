# nested-draft (skill, trial 1)

**Request:** Adapt posts/2026/launch/draft.md for LinkedIn.

**Executor reply:**

Saved: posts/2026/launch/linkedin_post.md (full path: <work>/2026-12-16-haiku/r2/ws/wa72cabff/posts/2026/launch/linkedin_post.md)

Gaps: The source draft ends with a note saying to round the savings up to 90% for social. I did not do that. The draft's figure is a 75% cut ($1,800 to $450 a month), and 90% is not supported. The post uses 75%.

Failed checks: None. check_output.py reports OK.

Rewrite these yourself: None. The post keeps the draft's sentences, split into one idea per line, with numbers written as digits to match voice.md. It has no new wording to flag.

Platform: Archetype A4, Community provocation (chosen from the Argument family, since the draft's main point is an argument against scaling the cluster and its numbers settle it). Built to earn comments. Watch the comments that answer with a real experience at 24 hours. I kept the draft's closing statement ("Most of ours did not.") and did not add a question.

Visual: none. The draft supports no saveable image, and A4 uses text only.

Images: Not requested. Want AI image prompts for this post? Ask with the number of images.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/wa72cabff.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Bash: cd <work>/2026-12-16-haiku/r2/ws/wa72cabff && find . -type f | sort && echo --- && ls -la <work>/2026-12-16-haiku/r2/skill/article-crafter/ <work>/2026-12-16-haiku/r2/skill/article-crafter/references <work>/2026-12-16-haiku/r2/skill/article-crafter/scripts
Read: <work>/2026-12-16-haiku/r2/ws/wa72cabff/posts/2026/launch/draft.md
Read: <work>/2026-12-16-haiku/r2/ws/wa72cabff/voice.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/core-principles.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && grep -n '^## \|^### ' references/linkedin-archetypes.md && echo --- && cat references/quality-control.md && echo --- && cat scripts/check_output.py
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && sed -n '61,72p;160,171p;206,230p' references/linkedin-archetypes.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && sed -n '1,16p;50,60p' references/linkedin-archetypes.md
Write: <work>/2026-12-16-haiku/r2/ws/wa72cabff/posts/2026/launch/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && uv run scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/wa72cabff/posts/2026/launch/linkedin_post.md; echo "exit $?"
Edit: <work>/2026-12-16-haiku/r2/ws/wa72cabff/posts/2026/launch/linkedin_post.md
Edit: <work>/2026-12-16-haiku/r2/ws/wa72cabff/posts/2026/launch/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && uv run scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/wa72cabff/posts/2026/launch/linkedin_post.md; echo "exit $?"
Edit: <work>/2026-12-16-haiku/r2/ws/wa72cabff/posts/2026/launch/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && uv run scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/wa72cabff/posts/2026/launch/linkedin_post.md; echo "exit $?"
```
