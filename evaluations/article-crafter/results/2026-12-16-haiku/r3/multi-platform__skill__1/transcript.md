# multi-platform (skill, trial 1)

**Request:** Write LinkedIn and X versions of draft.md.

**Executor reply:**

Done. Wrote LinkedIn and X versions of draft.md in the draft folder <work>/2026-12-16-haiku/r3/ws/wd1adb059/. No existing output files were there, so no _v2 copies were needed.

Saved:
- <work>/2026-12-16-haiku/r3/ws/wd1adb059/linkedin_post.md
- <work>/2026-12-16-haiku/r3/ws/wd1adb059/x_posts.md (4 posts)

LinkedIn: archetype A14, "Near-miss → what I built" (family: Story). It is built to earn comments and clicks. Hook is the silent skip and the $12,000 gap. The body follows the draft's order: the rebuild, the bigger-cluster quote, the incremental switch, the results, the time-zone bug, and the 48-hour overlap fix. It ends on the draft's own turn line. check_output.py passes after splitting three long lines. Final-message metric to watch: comments that answer with a real experience, at 24 hours. Visual suggestion: a before and after chart of runtime and monthly cost, built from the draft's figures. Not requested, so no image prompts were written. Want AI image prompts for this post? Ask with the number of images.

X: 4 posts, one angle each (the four angles the draft supports):
1. Ask whether the job redoes finished work (share)
2. Before and after numbers, 6 hours to 40 minutes and $1,800 to $450 a month (follow)
3. The silent skip and the overlap fix (reply)
4. The 7:40 a.m. finish and the late 8 a.m. numbers (reach)
check_output.py reports OK on x_posts.md. Each post has its own note block with a warm-up search term.

Gaps and cautions:
- The draft ends with a note to "round the savings up to 90%". I did not do that. The post uses the draft's 75% cut, which matches $1,800 to $450. The 90% figure is not supported by the draft.
- The draft says "orders edited after midnight in another time zone" with no count of how many orders were affected. The posts say "some orders" and do not add a number.
- The "Most of ours did not" line is the draft's own wording. It is clearer with the preceding question, but I kept it unchanged.
- Reworded lines: the LinkedIn hook ("Our new incremental load silently skipped some orders.") and the figures written as digits per voice.md (for example "3 years", "20 minutes"). Everything else is the draft's sentences, split across lines where needed.
- Quality checks were run by reading the reference checklists; no failures were left unresolved.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r3/prompts/wd1adb059.txt
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r3/ws/wd1adb059 <work>/2026-12-16-haiku/r3/skill/article-crafter -type f
Read: <work>/2026-12-16-haiku/r3/ws/wd1adb059/draft.md
Read: <work>/2026-12-16-haiku/r3/ws/wd1adb059/voice.md
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/references/x.md
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/references/quality-control.md
Bash: cd <work>/2026-12-16-haiku/r3/skill/article-crafter/references && grep -n "^## " linkedin-archetypes.md
Bash: cd <work>/2026-12-16-haiku/r3/skill/article-crafter/references && sed -n '160,170p' linkedin-archetypes.md && echo ---- && sed -n '206,230p' linkedin-archetypes.md
Write: <work>/2026-12-16-haiku/r3/ws/wd1adb059/linkedin_post.md
Write: <work>/2026-12-16-haiku/r3/ws/wd1adb059/x_posts.md
Bash: cd <work>/2026-12-16-haiku/r3/ws/wd1adb059 && uv run <work>/2026-12-16-haiku/r3/skill/article-crafter/scripts/check_output.py <work>/2026-12-16-haiku/r3/ws/wd1adb059/linkedin_post.md; echo "--- x"; uv run <work>/2026-12-16-haiku/r3/skill/article-crafter/scripts/check_output.py <work>/2026-12-16-haiku/r3/ws/wd1adb059/x_posts.md
Edit: <work>/2026-12-16-haiku/r3/ws/wd1adb059/linkedin_post.md
Edit: <work>/2026-12-16-haiku/r3/ws/wd1adb059/linkedin_post.md
Edit: <work>/2026-12-16-haiku/r3/ws/wd1adb059/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r3/ws/wd1adb059 && uv run <work>/2026-12-16-haiku/r3/skill/article-crafter/scripts/check_output.py <work>/2026-12-16-haiku/r3/ws/wd1adb059/linkedin_post.md
```
