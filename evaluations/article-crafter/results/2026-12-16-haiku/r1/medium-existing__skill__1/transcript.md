# medium-existing (skill, trial 1)

**Request:** Turn draft.md into a Medium article.

**Executor reply:**

Medium article written from draft.md, following the article-crafter SKILL.md (read from the path given in the prompt; no other copy of the skill was used).

Files (in the project root, which is also the draft folder):
- <work>/2026-12-16-haiku/r1/ws/w8704bf94/medium_article_v2.md (267 words)
- <work>/2026-12-16-haiku/r1/ws/w8704bf94/medium_notes_v2.md (publishing guide)

The existing medium_article.md was left untouched ("Older Medium draft"), so the new output is saved as _v2 for both files, as the skill's naming rule requires.

Choices made:
- Headline: "We stopped rebuilding the warehouse every night". Subtitle: "Incremental loads cut runtime from 6 hours to 40 minutes and compute cost by 75%" (new wording, built only from the draft's figures).
- Archetype: Claim, proof, takeaway (row 12), Authority game. No subheads, since the piece is under 600 words.
- Body is almost entirely the draft's own sentences. The only changes are numbers written as digits, per voice.md ("20 minutes", "5 weeks", "2 months", "week 2"), and "one region's" changed to "a region's".
- Audience and goal were already clear from the draft (data teams; "ask whether the job needs to redo work it already did"), and the gap check passed, so no questions were needed.
- Publishing: first choice Towards Data Engineering, fallback Data Engineer Things. Paywall it. Data Science Collective was ruled out because the article is below its 800-word ideal. The notes say the active-publication check must be done by the author.

Things to know:
- The draft ends with an editor note asking to round the savings "up to 90%". I did not use it: the draft's own figures give 75% ($1,800 to $450), and the note would break the truth rule. The note is not in the article.
- Nothing in the article is invented. Medium-specific facts in the notes come from the skill's reference files.
- No image prompts were requested. Want AI image prompts for this post? Ask with the number of images.
- I did not run the full quality-control pass as a separate written report. I checked the hard gates (truth, meaning, clean output) against the draft during writing, and found no failures.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/w8704bf94.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r1/ws/w8704bf94 <work>/2026-12-16-haiku/r1/skill/article-crafter -not -path '*/.git*' | head -200
Read: <work>/2026-12-16-haiku/r1/ws/w8704bf94/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/w8704bf94/voice.md
Read: <work>/2026-12-16-haiku/r1/ws/w8704bf94/medium_article.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/medium.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/medium-publishing.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/quality-control.md
Write: <work>/2026-12-16-haiku/r1/ws/w8704bf94/medium_article_v2.md
Bash: cd <work>/2026-12-16-haiku/r1/ws/w8704bf94 && wc -w medium_article_v2.md && cmp medium_article.md medium_article.md && ls -la && python3 -c "print(len('Switching a nightly sales warehouse job to incremental loads cut runtime from 6 hours to 40 minutes, with the time-zone bug we hit along the way.'), len('Incremental Loads vs Rebuilding a Nightly Warehouse'))"
Write: <work>/2026-12-16-haiku/r1/ws/w8704bf94/medium_notes_v2.md
Edit: <work>/2026-12-16-haiku/r1/ws/w8704bf94/medium_notes_v2.md
```
