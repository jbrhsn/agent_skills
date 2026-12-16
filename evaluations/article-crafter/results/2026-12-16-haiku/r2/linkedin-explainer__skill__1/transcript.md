# linkedin-explainer (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**

Saved: linkedin_post.md, at <work>/2026-12-16-haiku/r2/ws/we72fa307/linkedin_post.md (draft folder is the project root, so no _v2 copy was needed).

Archetype: A12 Explainer or reference (family Thing, row 12). Signal it is built to earn: reposts. The draft compares three options with trade-offs and gives the author's own rule.

Gaps:
- The draft's "Note to whoever edits this for social: say merge is 90% cheaper" line is not in the post. The draft gives no such figure, and it contradicts the draft's own "I have not measured the three on the same data." The post keeps that honest limit.
- No baseline or figures beyond the draft's 1 million row threshold and the updated_at requirement.

Failed checks: none. check_output.py reported OK. The post passed the pre-save checks by eye: no hashtags, no emoji, no exclamation marks, numbers as digits per voice.md, no question opener, one list marker (arrow), plain text.

Rewrite these yourself: the hook and line 2 ("3 ways to load a warehouse table..." / "Each one comes with a trade-off.") are the most rewritten lines, since the draft opens with a heading. The "How I choose" block is restructured from the draft's single sentence into three arrow lines.

Visual: none supported by the draft. A comparison table of the three loads (what it suits, trade-off, cost driver) could be built in a diagram tool if the author wants one.

Metric to watch (reposts): saves and reposts in post analytics at 7 days.

Want AI image prompts for this post? Ask with the number of images.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/we72fa307.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r2/ws/we72fa307 -not -path '*/.git/*' | head -100
Read: <work>/2026-12-16-haiku/r2/ws/we72fa307/voice.md
Read: <work>/2026-12-16-haiku/r2/ws/we72fa307/draft.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/core-principles.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && grep -n '^#' references/linkedin-archetypes.md && ls -R . | head -50
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/quality-control.md
Write: <work>/2026-12-16-haiku/r2/ws/we72fa307/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && python3 scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/we72fa307/linkedin_post.md; echo "exit=$?"
```
