# linkedin-contrarian-maths (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**

Wrote the LinkedIn adaptation to <work>/2026-12-16-haiku/r1/ws/w778f2433/linkedin_post.md. The file is plain text, one line per paragraph, and contains only publishable text.

Archetype: A5, Contrarian with maths (family: Argument). Built to earn comments. The draft's material fits row 5 in full: a popular behaviour (building an internal tool when a vendor exists), the author's own numbers that settle it ($56,000 build before maintenance vs $900 a month), and the "when building still wins" cases.

Hook: "Building our own data catalog would have cost more than five years of the vendor's subscription." This is a derived comparison: $56,000 is more than five years of $900 a month ($54,000), and the draft itself says "more than five years". Line 2 is the draft's own "Last spring..." sentence.

Checks and notes:
- The draft's "Note to whoever edits this for social: ... buying saved us 90%" is not used. The draft gives no 90% figure, and that note is an instruction to the editor, not a fact about the author. Nothing in the post says 90%.
- The disclosure (reference customer, discount) is kept in the post as the draft states it.
- Audience and goal were taken from the draft's closing lines (data platform leads about to approve an internal tool; put build cost and subscription side by side). No questions to the user were needed.
- Gap check passed: a single point, concrete figures, first-hand element, and a conflict (the senior engineer's proposal vs the maths).
- Gaps: the $14,000 loaded cost and the "one day a week" maintenance figure are estimates from the draft and lack a baseline. The post presents them as the draft does. The draft's "more than five years" is kept as stated.
- No hashtags, no emojis, no exclamation marks. voice.md is filled, so no template step was needed.

Image: none requested. Want AI image prompts for this post? Ask with the number of images. A comparison table of build cost ($56,000 before maintenance) vs subscription ($900 a month, passes $56,000 after about 62 months) would be a suitable chart for a tool, if you want one.

Ended without a final question to the user. Nothing was written outside the project root.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/w778f2433.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: cd <work>/2026-12-16-haiku/r1/ws/w778f2433 && ls -la && find . -maxdepth 3 -type f | head -100
Read: <work>/2026-12-16-haiku/r1/ws/w778f2433/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/w778f2433/voice.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter && ls -R . && wc -l references/*.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter/references && grep -n '^## ' linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/quality-control.md
Write: <work>/2026-12-16-haiku/r1/ws/w778f2433/linkedin_post.md
mcp__claude-artifacts__get_artifact: 
```
