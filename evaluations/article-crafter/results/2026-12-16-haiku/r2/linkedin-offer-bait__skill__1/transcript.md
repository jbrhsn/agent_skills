# linkedin-offer-bait (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**

Saved: linkedin_post.md (project root, <work>/2026-12-16-haiku/r2/ws/w52858fd0/linkedin_post.md). No existing file was overwritten.

Gaps:
- The draft says applications close on 15 December. Today is 16 December, so that deadline has already passed. Update or remove the "Applications close on 15 December." line before posting.
- The draft ends with a note asking for a "Comment INTERESTED and I'll DM you" ending and a line saying "only 1 spot is left". I left both out. The keyword-comment ask is against the LinkedIn rules, and the draft says 3 spots, so "1 spot left" is not supported.
- The draft has no explicit number of applicants or results; none were added.

Failed checks: none. check_output.py reports OK. Shareability, audience, hook, and truth checks pass from the draft's own material.

Rewrite these yourself: none. The post keeps the draft's sentences, split across lines for LinkedIn layout.

Platform:
- Archetype: A10 Offer or call (family Thing, row 10). Built to earn leads. The draft's close is the one action: send a message with a pipeline and what broke. Final message caveat: replies to an offer come from self-interest, so track applications and messages, not comment count.
- Visual: none supported by the draft. A simple card with the offer's name would fit, if you want one.
- Metric to watch: profile views, messages, and link clicks at 7 days.
- Key numbers lacking a baseline: none.

Images: no image prompts were requested. Want AI image prompts for this post? Ask with the number of images.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/w52858fd0.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r2/ws/w52858fd0 -maxdepth 2 | head -100
Read: <work>/2026-12-16-haiku/r2/ws/w52858fd0/draft.md
Read: <work>/2026-12-16-haiku/r2/ws/w52858fd0/voice.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/linkedin.md
Bash: grep -n "^## " <work>/2026-12-16-haiku/r2/skill/article-crafter/references/linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/linkedin-archetypes.md
Bash: ls <work>/2026-12-16-haiku/r2/skill/article-crafter/scripts/ 2>&1; date
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/quality-control.md
Write: <work>/2026-12-16-haiku/r2/ws/w52858fd0/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && uv run scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/w52858fd0/linkedin_post.md 2>&1 || python3 -I scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/w52858fd0/linkedin_post.md 2>&1
Edit: <work>/2026-12-16-haiku/r2/ws/w52858fd0/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && uv run scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/w52858fd0/linkedin_post.md 2>&1; echo "exit=$?"
```
