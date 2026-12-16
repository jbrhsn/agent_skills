# multi-platform (skill, trial 1)

**Request:** Write LinkedIn and X versions of draft.md.

**Executor reply:**

Wrote LinkedIn and X versions of draft.md in the project folder <work>/2026-12-16-haiku/r2/ws/wf42e4146/. No existing output files were there, so no _v2 copies were needed.

Saved:
- <work>/2026-12-16-haiku/r2/ws/wf42e4146/linkedin_post.md (one post, archetype A14 "Near-miss, then what I built", signal: comments and clicks). The output passes the skill's scripts/check_output.py.
- <work>/2026-12-16-haiku/r2/ws/wf42e4146/x_posts.md (three posts, each in its own code block with a note block):
  1. Overlap window fix for the skipped orders (job: save).
  2. Cheaper fix: incremental loads versus a bigger cluster, with the before and after figures (job: share).
  3. The question to ask before scaling (job: reply).

Key findings:
- The draft has a note at the bottom asking the editor to "round the savings up to 90%". I did not do that. The draft's real figure is a 75% cut ($1,800 to $450 a month), and the skill forbids invented or rounded-up figures, so the posts use 75%.
- Audience is data teams running production pipelines, and the goal is that they check whether their jobs redo finished work. The draft supports both, so no questions were asked.
- The LinkedIn post contains the draft's own sentences, split into lines. Its results list and the $12,000 gap are kept.
- Nothing in the X posts is unsupported by the draft. The notes say "None in the draft" where no screenshot or source exists.
- Neither output has a visual the draft supports as a screenshot. The X post 2 note suggests a before and after chart, to be built in a chart tool from the draft's figures.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/wf42e4146.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r2/ws/wf42e4146 <work>/2026-12-16-haiku/r2/skill/article-crafter -type f
Read: <work>/2026-12-16-haiku/r2/ws/wf42e4146/draft.md
Read: <work>/2026-12-16-haiku/r2/ws/wf42e4146/voice.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/x.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/quality-control.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/linkedin-archetypes.md
Write: <work>/2026-12-16-haiku/r2/ws/wf42e4146/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && python3 scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/wf42e4146/linkedin_post.md; echo "exit=$?"
Edit: <work>/2026-12-16-haiku/r2/ws/wf42e4146/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && python3 scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/wf42e4146/linkedin_post.md; echo "exit=$?"
Write: <work>/2026-12-16-haiku/r2/ws/wf42e4146/x_posts.md
Bash: cd <work>/2026-12-16-haiku/r2/ws/wf42e4146 && grep -n "\-\-\|—" linkedin_post.md x_posts.md; wc -m linkedin_post.md; awk 'BEGIN{RS="```text"} NR>1{split($0,a,"```"); print length(a[1])}' x_posts.md
```
