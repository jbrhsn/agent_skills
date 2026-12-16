# review-medium (skill, trial 2)

**Request:** Make my Medium article more shareable.

**Executor reply:**

Reviewed and rewrote the Medium article in <work>/2026-12-16-haiku/r4/ws/w446ccd30 (not a git repo; the draft folder is the project root).

Review: <work>/2026-12-16-haiku/r4/ws/w446ccd30/medium_article_virality.md
- Rating: 2.5/10, Not ready (5.0/20 points). Archetype 12, Claim, proof, takeaway; game Authority.
- Reach-killers: the headline is a question; the closing asks readers to comment and to follow; the opener uses signposting ("In this article we will look at how to make them faster").
- Weak or Missing: no subtitle, no limit or catch (the draft has one, which the post leaves out), tension is soft ("Sometimes the numbers were late"), the closing line is generic, subheads are labels.

Rewrite: <work>/2026-12-16-haiku/r4/ws/w446ccd30/medium_article_v2.md
- Applied all 7 Ready fixes: draft title as headline; background opener and signposting cut; closing asks cut; the draft's "It was not clean" catch paragraph added; the draft's "Twice in one month" sentence replaces "Sometimes the numbers were late"; subtitle "Incremental loads, and the orders they silently skipped"; closing line replaced with the draft's "Before you scale the machine..." line; subheads made into claims.
- Every new sentence is the draft's own. No new figures. The draft's "round the savings up to 90%" note in the draft was not applied, and no 90% figure appears anywhere.
- No open "Needs you" questions. The original medium_article.md is unchanged.

Publishing notes: <work>/2026-12-16-haiku/r4/ws/w446ccd30/medium_notes_v2.md
- First choice Towards Data Engineering, fallback Data Engineer Things, paywall on. Publication activity and terms were not checked against live pages; the author should confirm "Last published" before submitting.

Failed checks: none known. The check_output.py script covers LinkedIn and X only, so it was not run for Medium. Also not verified: current publication activity and Medium rules, which come from the skill's reference file dated 27 November 2026.

Want AI image prompts for this post? Ask with the number of images.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r4/prompts/w446ccd30.txt
Read: <work>/2026-12-16-haiku/r4/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r4/ws/w446ccd30 <work>/2026-12-16-haiku/r4/skill/article-crafter -not -path '*/.git*' | head -100
Read: <work>/2026-12-16-haiku/r4/skill/article-crafter/references/virality.md
Read: <work>/2026-12-16-haiku/r4/ws/w446ccd30/medium_article.md
Read: <work>/2026-12-16-haiku/r4/ws/w446ccd30/voice.md
Read: <work>/2026-12-16-haiku/r4/ws/w446ccd30/draft.md
Read: <work>/2026-12-16-haiku/r4/skill/article-crafter/references/medium.md
Read: <work>/2026-12-16-haiku/r4/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r4/skill/article-crafter/references/quality-control.md
Read: <work>/2026-12-16-haiku/r4/skill/article-crafter/references/medium-publishing.md
Write: <work>/2026-12-16-haiku/r4/ws/w446ccd30/medium_article_virality.md
Write: <work>/2026-12-16-haiku/r4/ws/w446ccd30/medium_article_v2.md
Bash: cd <work>/2026-12-16-haiku/r4/ws/w446ccd30 && wc -w medium_article_v2.md && printf '%s' 'Incremental Loads for a Nightly Data Pipeline, Explained' | wc -c && printf '%s' 'Switching a nightly sales pipeline from full rebuilds to incremental loads cut runtime from 6 hours to 40 minutes, with one catch.' | wc -c
Bash: printf '%s' 'Switching a nightly sales pipeline from full rebuilds to incremental loads cut runtime from 6 hours to 40 minutes, with one silent data gap to watch for.' | wc -c
Write: <work>/2026-12-16-haiku/r4/ws/w446ccd30/medium_notes_v2.md
```
