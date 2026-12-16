# review-medium (skill, trial 1)

**Request:** Make my Medium article more shareable.

**Executor reply:**

Applied the rest of the report. The rewrite is saved as a new version. The original medium_article.md, draft.md, voice.md and the review report are unchanged.

**Saved:**
- <work>/2026-12-16-haiku/r3/ws/w8531a312/medium_article_v2.md
- <work>/2026-12-16-haiku/r3/ws/w8531a312/medium_notes_v2.md (publishing guide: Towards Data Engineering first, Data Engineer Things as fallback, paywall it)
- Review: <work>/2026-12-16-haiku/r3/ws/w8531a312/medium_article_virality.md (rated 3/10, Not ready)

**Applied (all Ready fixes):**
1. Headline changed from the question to "We stopped rebuilding the warehouse every night." Opening changed to the draft's first sentence.
2. Subtitle added: "Ask whether the job needs to redo work it already did."
3. Week-two time-zone bug added from the draft, with the $12,000 gap.
4. 48-hour overlap fix and its 4-minute cost added from the draft.
5. Subheads rewritten as claims from the draft's wording. "## Conclusion" removed.
6. Closing asks ("Thanks for reading", "Follow me", "Let me know your thoughts") removed. The draft's takeaway is the last paragraph.

**Not applied:** the shareability fix needs your answer to "Who is the one colleague you would forward this to, and what would they do with it?" Reply with that and I can add a line for it. I did not guess.

**Gaps:**
- The article is about 240 words. Medium's typical run for this archetype is 1,000 to 2,000 words. I did not pad it, because the draft does not hold more material beyond the points used.
- The draft has a note asking to round the savings up to 90%. I ignored it. The draft's own figure is a 75% cut ($1,800 to $450 a month), and the article uses that.
- The subtitle and the first subhead partly repeat the first lines. Medium's rules allow this, but you may want to trim the repetition when you read it through.

**Checks:** all figures and names match the draft. No new facts were added. The SEO title, slug, description and five tags are in medium_notes_v2.md. Check the publication's "Last published" date and guideline before you submit.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r3/prompts/w8531a312.txt
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r3/ws/w8531a312 <work>/2026-12-16-haiku/r3/skill/article-crafter -not -path '*/.git*' | head -100
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/references/virality.md
Read: <work>/2026-12-16-haiku/r3/ws/w8531a312/medium_article.md
Read: <work>/2026-12-16-haiku/r3/ws/w8531a312/voice.md
Read: <work>/2026-12-16-haiku/r3/ws/w8531a312/draft.md
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/references/medium.md
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/references/quality-control.md
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/references/medium-publishing.md
Write: <work>/2026-12-16-haiku/r3/ws/w8531a312/medium_article_virality.md
Write: <work>/2026-12-16-haiku/r3/ws/w8531a312/medium_article_v2.md
Write: <work>/2026-12-16-haiku/r3/ws/w8531a312/medium_notes_v2.md
```
