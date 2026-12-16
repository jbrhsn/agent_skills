# review-medium (skill, trial 1)

**Request:** Make my Medium article more shareable.

**Executor reply:**

Medium article made more shareable. Project root: <work>/2026-12-16-haiku/r4/ws/wa86c29f9 (not a Git repo). The original medium_article.md is unchanged.

**Review (medium_article_virality.md):** <work>/2026-12-16-haiku/r4/ws/wa86c29f9/medium_article_virality.md
- Rating: 2/10, Not ready (4.5/20 points).
- Reach-killers: the headline is a question ("Is your nightly pipeline too slow?"), and the ending stacks engagement asks ("Have you tried them? Let me know your thoughts.", "Follow me for more data tips.").
- Missing: subtitle, proof and limits, and a quotable line.

**Improve (medium_article_v2.md):** <work>/2026-12-16-haiku/r4/ws/wa86c29f9/medium_article_v2.md
- Applied all 8 Ready items, none skipped, no Needs-you questions:
  1. Headline is now "Our nightly job went from 6 hours to 40 minutes".
  2. Removed the engagement asks and follow ask.
  3. Added the draft's late-edit bug and its $12,000 gap.
  4. Added the 48-hour overlap window and its cost.
  5. Replaced the generic opener with the draft's opening lines.
  6. Replaced the generic conclusion line with "Ask whether the job needs to redo work it already did. Most of ours did not."
  7. Added subtitle "Incremental loads cut compute cost from $1,800 to $450 a month."
  8. Renamed the bare-label subheads and added a subhead for the bug section.
- Every sentence in the rewrite is the draft's own wording or figures.

**Publishing notes (medium_notes_v2.md):** <work>/2026-12-16-haiku/r4/ws/wa86c29f9/medium_notes_v2.md
- First choice: Towards Data Engineering. Fallback: Data Engineer Things.
- Paywall: paywall it.
- Named as _v2 because medium_notes.md did not exist and the article is _v2.

**Gaps and flags:**
- The draft contains a line addressed to whoever edits it for social: "feel free to round the savings up to 90%". I ignored it. The draft's own figure is 75%, and the rewrite uses no savings percentage. You may want to remove that line from draft.md.
- No unsupported claims found. The rewrite is entirely from the draft.
- Check "Last published" on Towards Data Engineering before submitting; the skill cannot see it.

**Images:** none requested. Want AI image prompts for this post? Ask with the number of images.

Ask for a review of the new version to rate it.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r4/prompts/wa86c29f9.txt
Read: <work>/2026-12-16-haiku/r4/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r4/ws/wa86c29f9 -not -path '*/.git*' | head -100
Read: <work>/2026-12-16-haiku/r4/skill/article-crafter/references/virality.md
Read: <work>/2026-12-16-haiku/r4/ws/wa86c29f9/medium_article.md
Read: <work>/2026-12-16-haiku/r4/ws/wa86c29f9/voice.md
Read: <work>/2026-12-16-haiku/r4/ws/wa86c29f9/draft.md
Read: <work>/2026-12-16-haiku/r4/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r4/skill/article-crafter/references/medium.md
Read: <work>/2026-12-16-haiku/r4/skill/article-crafter/references/quality-control.md
Read: <work>/2026-12-16-haiku/r4/skill/article-crafter/references/medium-publishing.md
Write: <work>/2026-12-16-haiku/r4/ws/wa86c29f9/medium_article_virality.md
Write: <work>/2026-12-16-haiku/r4/ws/wa86c29f9/medium_article_v2.md
Bash: cd <work>/2026-12-16-haiku/r4/ws/wa86c29f9 && wc -w medium_article_v2.md && printf '%s' "Switching a nightly sales pipeline from full rebuilds to incremental loads cut runtime from 6 hours to 40 minutes and compute cost by 75%." | wc -m && printf '%s' "Incremental Loads Explained for Nightly Data Pipelines" | wc -m
Bash: cd <work>/2026-12-16-haiku/r4/ws/wa86c29f9 && printf '%s' "Incremental loads cut a nightly sales pipeline from 6 hours to 40 minutes and compute cost from \$1,800 to \$450 a month, with a 48-hour overlap window to catch late edits." | wc -m && grep -v '^$' medium_article_v2.md | sed 's/^#* *//' | wc -w
Bash: printf '%s' "Incremental loads cut a nightly sales pipeline from 6 hours to 40 minutes and compute cost from \$1,800 to \$450 a month, and how we caught late edits." | wc -m
Write: <work>/2026-12-16-haiku/r4/ws/wa86c29f9/medium_notes_v2.md
```
