# linkedin-contrarian-maths (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**

Saved: linkedin_post.md at the project root (<work>/2026-12-16-haiku/r2/ws/w0e77ebb1/linkedin_post.md). The file is plain text, and check_output.py reports OK.

Archetype: A5 Contrarian with maths, built to earn comments. The hook is the draft's own first sentence (the command formula is used for the closing line instead). The draft's own sentences are kept; only splitting into lines was done, plus the closing line "Before you do, put the build cost and the subscription side by side." from the draft.

Gaps:
- The $14,000 loaded cost and the "one day a week" maintenance time are the author's estimates, as the draft states them.
- "More than five years" is the draft's own claim, not one I worked out.
- The draft's note telling the editor to write "buying saved us 90%" was left out. The draft gives no such figure, so it is not in the post.
- The vendor disclosure is kept in the post.

Failed checks: none.

Rewrite these yourself: none. The post uses only the draft's sentences, split across lines.

Visual: a side-by-side table of build vs subscription, with the draft's inputs: two engineers, eight weeks, about $14,000 per engineer per month, $56,000 before maintenance, and $900 per month for the vendor. Built in a diagram or table tool, not generated.

Metric to watch: comments that answer with a real experience, at 24 hours.

Want AI image prompts for this post? Ask with the number of images.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/w0e77ebb1.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Bash: cd <work>/2026-12-16-haiku/r2/ws/w0e77ebb1 && ls -la && find . -maxdepth 2 | head -50
Bash: ls -la <work>/2026-12-16-haiku/r2/skill/article-crafter/ <work>/2026-12-16-haiku/r2/skill/article-crafter/references <work>/2026-12-16-haiku/r2/skill/article-crafter/scripts
Read: <work>/2026-12-16-haiku/r2/ws/w0e77ebb1/draft.md
Read: <work>/2026-12-16-haiku/r2/ws/w0e77ebb1/voice.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/core-principles.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter/references && grep -n "^## \|^### " linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/quality-control.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/scripts/check_output.py
Write: <work>/2026-12-16-haiku/r2/ws/w0e77ebb1/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r2/ws/w0e77ebb1 && python3 -I <work>/2026-12-16-haiku/r2/skill/article-crafter/scripts/check_output.py linkedin_post.md; echo "exit=$?"
Edit: <work>/2026-12-16-haiku/r2/ws/w0e77ebb1/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r2/ws/w0e77ebb1 && python3 -I <work>/2026-12-16-haiku/r2/skill/article-crafter/scripts/check_output.py linkedin_post.md; echo "exit=$?"
```
