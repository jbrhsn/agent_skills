# x-long (skill, trial 1)

**Request:** Write a long X post from draft.md.

**Executor reply:**

Wrote the long X post to <work>/2026-12-16-haiku/r1/ws/wb13c5c79/x_posts.md (project-root-relative: x_posts.md).

It is one post, 1,386 characters including line breaks, inside the 1,200-3,500 range for an explicit long post. It uses the staircase structure, with one sentence per paragraph and a turn after the first two lines. The hook is "We stopped rebuilding the warehouse every night." followed by the cluster-versus-incremental-loads stakes. The closer is "Most of ours did not." Its note block gives job (follow), evidence, image (none needed) and warm-up search ("incremental loads").

Things to know:
- The draft ends with a note saying to round the savings up to 90%. I did not do that. The draft's own numbers give a 75% cut ($1,800 to $450), so the post keeps 75%. The note is not in the post.
- No audience or goal questions were needed. The draft names "other data teams" and closes with advice to them. The gap check passed: concrete figures, a first-hand story, and a conflict (the $12,000 gap).
- Unsupported or unverified items: none found. Every number in the post appears in the draft.
- Shareability and quality checks: all passed on the first pass. Nothing needed a revision pass.
- No images were requested. If you want AI image prompts for this post, ask with the number of images. A real before/after screenshot of the run history would be stronger proof than an AI image.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/wb13c5c79.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: ls -la <work>/2026-12-16-haiku/r1/ws/wb13c5c79 && find <work>/2026-12-16-haiku/r1/skill/article-crafter -type f
Read: <work>/2026-12-16-haiku/r1/ws/wb13c5c79/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/wb13c5c79/voice.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/x.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/quality-control.md
Write: <work>/2026-12-16-haiku/r1/ws/wb13c5c79/x_posts.md
Bash: cd <work>/2026-12-16-haiku/r1/ws/wb13c5c79 && awk '/^```text$/{f=1;next} /^```$/{f=0} f' x_posts.md | wc -m && awk '/^```text$/{f=1;next} /^```$/{f=0} f' x_posts.md | head -3 | wc -w && grep -c '—' x_posts.md; grep -n ';' x_posts.md
```
