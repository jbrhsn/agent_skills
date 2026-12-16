# medium-existing (skill, trial 1)

**Request:** Turn draft.md into a Medium article.

**Executor reply:**

Saved: medium_article_v2.md and medium_notes_v2.md in <work>/2026-12-16-haiku/r2/ws/w75d07074/. The existing medium_article.md (the author's older draft) is untouched, so the new files use the _v2 suffix.

Gaps: none in the draft's facts. Two things were left out or noted:
- The draft ends with a note asking the editor to round the savings up to 90%. I left it out. The draft's own figures give a 75% cut ($1,800 to $450), so 90% would be a false claim.
- voice.md gives no years of experience, so the notes ask the author to add their own to the Medium bio.
Towards Data Engineering's minimum length is not stated, so the notes do not check the article's length against one.

Failed checks: none. The article keeps the draft's own sentences with no additions. The subtitle is 12 words and the SEO description is 143 characters.

Rewrite these yourself: none needed.

Platform (Medium):
- Archetype and game: claim, proof, takeaway (row 12), Authority game. Its length is about 258 words, about 1 min read.
- First choice: Towards Data Engineering. Fallback: Data Engineer Things.
- Paywall: paywalled. The friend link goes off Medium, never at the top.
- Check each publication's "Last published" date before submitting.

Images: none requested. Want AI image prompts for this post? Ask with the number of images.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/w75d07074.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Bash: ls -la <work>/2026-12-16-haiku/r2/ws/w75d07074 && find <work>/2026-12-16-haiku/r2/skill/article-crafter -type f
Read: <work>/2026-12-16-haiku/r2/ws/w75d07074/draft.md
Read: <work>/2026-12-16-haiku/r2/ws/w75d07074/voice.md
Read: <work>/2026-12-16-haiku/r2/ws/w75d07074/medium_article.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/medium.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/quality-control.md
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/references/medium-publishing.md
Write: <work>/2026-12-16-haiku/r2/ws/w75d07074/medium_article_v2.md
Bash: cd <work>/2026-12-16-haiku/r2/ws/w75d07074 && wc -w medium_article_v2.md && printf '%s' "Incremental loads cut our nightly sales job from 6 hours to 40 minutes. Here is the silent bug they caused and how we fixed it." | wc -m && printf '%s' "Incremental Loads vs Full Rebuilds for a Nightly Sales Job" | wc -m
Bash: printf '%s' "Incremental loads cut our nightly sales job from 6 hours to 40 minutes. Here is the silent bug they caused, how Finance caught it, and the fix." | wc -m
Write: <work>/2026-12-16-haiku/r2/ws/w75d07074/medium_notes_v2.md
```
