# medium-incident (skill, trial 1)

**Request:** Turn draft.md into a Medium article.

**Executor reply:**

**Saved:** medium_article.md and medium_notes.md are in the project root (<work>/2026-12-16-haiku/r5/ws/w81a1a5b5/medium_article.md and <work>/2026-12-16-haiku/r5/ws/w81a1a5b5/medium_notes.md). Neither file existed before, so no _v2 copy was needed. draft.md and voice.md were not changed.

**Gaps:**
- The draft's parenthetical "(a made-up name for this write-up, the project asked not to be named)" is kept in the article's first paragraph. Remove or reword it before publishing if you want the piece to read as a real incident.
- The 410,000 dollar loss and the 17 minutes have no baseline in the draft (no vault size before the attack).
- The bot theory stays flagged as speculation, as in the draft.
- No mismatch between the draft's topic and voice.md's expertise.

**Failed checks:** None.

**Rewrite these yourself:** None. Every paragraph uses the draft's own sentences. The subtitle and the subhead "What this fix does not cover" are new wording.

**Platform:** Medium. Notes are at the path above. First choice is self-publish now (Moment game, time-sensitive incident), fallback is CoinsBench for a later evergreen follow-up, and the paywall decision is to paywall it.

Want AI image prompts for this post? Ask with the number of images.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r5/prompts/w81a1a5b5.txt
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/SKILL.md
Bash: ls -la <work>/2026-12-16-haiku/r5/ws/w81a1a5b5
Read: <work>/2026-12-16-haiku/r5/ws/w81a1a5b5/draft.md
Read: <work>/2026-12-16-haiku/r5/ws/w81a1a5b5/voice.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/medium.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/quality-control.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/medium-publishing.md
Write: <work>/2026-12-16-haiku/r5/ws/w81a1a5b5/medium_article.md
Bash: cd <work>/2026-12-16-haiku/r5/ws/w81a1a5b5 && wc -w medium_article.md && printf '%s' 'Smart Contract Upgrade Exploit Explained' | wc -c && printf '%s' 'A bridge lost 410,000 dollars in 17 minutes after an upgrade left initialize uncalled. Here is the gap, and the one-line check to run on your own upgrade scripts today.' | wc -c
Bash: printf '%s' 'An upgrade left initialize uncalled, and a bridge lost 410,000 dollars in 17 minutes. Here is the gap and how to check your deploy scripts.' | wc -c; printf '%s' 'The deploy script did not call initialize, and an attacker took the fee vault' | wc -w
Bash: printf '%s' 'An upgrade left initialize uncalled, and a bridge lost 410,000 dollars in 17 minutes. Here is the gap and how to check your own deploy scripts.' | wc -c
Write: <work>/2026-12-16-haiku/r5/ws/w81a1a5b5/medium_notes.md
```
