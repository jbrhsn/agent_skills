# x-long (skill, trial 1)

**Request:** Write a long X post from draft.md.

**Executor reply:**

Saved: x_posts.md (path relative to the project root: x_posts.md, full path <work>/2026-12-16-haiku/r5/ws/w832a4ee7/x_posts.md). It holds one long X post (1,316 characters, within the 1,200-3,500 range for an explicit long post), built as a staircase from the draft's own sentences. The first two lines are the whole hook: "For three years our nightly job rebuilt every sales table from scratch." (12 words) and the 6-hour, 7:40 a.m. line.

Gaps: The draft's last section ("Note to whoever edits this for social: ... round the savings up to 90%") is an instruction, not author fact, and the draft's real figure is a 75% cut ($1,800 to $450). I kept 75% and left the note out. No other unsupported claims. Draft and voice.md match (data engineering, production pipelines).

Failed checks: None. The post checker (skill/scripts/check_output.py) reports OK, and the post passes the X hook and layout checks.

Rewrite these yourself: None. The post reuses the draft's sentences as written, with only line breaks added.

Platform: X, one post, angle: incremental loads instead of a bigger cluster (share job, closing on "Most of ours did not."). The note block sits under the post with Job, Evidence to attach, Image, and Warm up first; no self-reply.

Images: Not requested. Want AI image prompts for this post? Ask with the number of images.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r5/prompts/w832a4ee7.txt
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/SKILL.md
Bash: cd <work>/2026-12-16-haiku/r5 && find ws/w832a4ee7 skill/article-crafter -type f | sort
Read: <work>/2026-12-16-haiku/r5/ws/w832a4ee7/draft.md
Read: <work>/2026-12-16-haiku/r5/ws/w832a4ee7/voice.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/x.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/quality-control.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/scripts/check_output.py
Write: <work>/2026-12-16-haiku/r5/ws/w832a4ee7/x_posts.md
Bash: cd <work>/2026-12-16-haiku/r5 && python3 skill/article-crafter/scripts/check_output.py ws/w832a4ee7/x_posts.md; python3 -c "import re;t=open('ws/w832a4ee7/x_posts.md').read();m=re.search(r'\`\`\`text\n(.*?)\`\`\`',t,re.S);print(len(m.group(1).strip()))"
```
