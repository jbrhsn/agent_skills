# linkedin-normal (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**

Saved: <work>/2026-12-16-haiku/r2/ws/w09dd0761/linkedin_post.md (the draft folder is the project root, since draft.md sits there).

Gaps: none that block the post. I did not use the draft's note to round the savings up to 90%: the draft states 75% ($1,800 to $450), and the post keeps that figure. The draft has no separate baseline for the $1,100 bigger-cluster quote beyond the draft's own wording, so none was added.

Failed checks: none. scripts/check_output.py reports OK after one split (the "What I would tell other data teams:" line was split from its sentence).

Rewrite these yourself: the first line ("Our incremental load silently skipped orders and left a $12,000 gap.") and the closing question ("Has an incremental load ever skipped rows for you?") are new wording; the rest keeps the draft's sentences, split across lines.

Platform: LinkedIn, archetype A14 "Near-miss → what I built" (family: Story). Built to earn comments and clicks. Final message: the archetype's skeleton was used with the draft's own material (confession hook, credibility line, the silently skipped orders as the forensic detail, the 48-hour overlap window as the built fix).
Visual: none supported by the draft beyond the timeline figures; a diagram of the warning sign (orders with an older updated_at) would be optional and would need the author's own chart.
Metric to watch: comments that answer the question with a real experience, not one-word replies, at 24 hours.

Images: not requested. Want AI image prompts for this post? Ask with the number of images.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/w09dd0761.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r2/ws/w09dd0761 -maxdepth 3 | head -100
Read: <work>/2026-12-16-haiku/r2/ws/w09dd0761/draft.md
Read: <work>/2026-12-16-haiku/r2/ws/w09dd0761/voice.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/linkedin.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && grep -n "^## " references/linkedin-archetypes.md | head -60 && grep -n "Near-miss" references/linkedin-archetypes.md && ls scripts references
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/quality-control.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && sed -n '160,170p' references/linkedin-archetypes.md && echo ---- && sed -n '1,16p' references/linkedin-archetypes.md | head -5 && echo ---- && sed -n '1,40p' scripts/check_output.py | head -40
Write: <work>/2026-12-16-haiku/r2/ws/w09dd0761/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && python3 scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/w09dd0761/linkedin_post.md; echo "exit $?"; wc -c <work>/2026-12-16-haiku/r2/ws/w09dd0761/linkedin_post.md
Edit: <work>/2026-12-16-haiku/r2/ws/w09dd0761/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && python3 scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/w09dd0761/linkedin_post.md; echo "exit $?"
```
