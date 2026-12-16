# medium-news (skill, trial 1)

**Request:** Turn draft.md into a Medium article.

**Executor reply:**

Wrote the Medium article for draft.md, using the coordinator's audience and goal: data engineers deciding whether to upgrade, who should check peak memory on their own machine first.

Files (in <work>/2026-12-16-haiku/r1/ws/w0e0966bf/):
- medium_article.md: headline "Tablestore 3.0 Cut Our Nightly Rollup by More Than Half, and Raised Peak Memory", subtitle "The speedup was real, but on a 16 GB machine the job started swapping.", about 200 words. Mostly the draft's own sentences, with a "What this does not show" section for the limits and a closing line asking readers to measure peak memory on their own machine before upgrading.
- medium_notes.md: archetype News + personal test, game Moment, self-publish now, paywall on, SEO title, slug, description, five tags, visual plan, and series ideas taken only from the draft.

Points to know:
- The draft ends with a note asking for "90% faster". The measured median drop is 214 s to 96 s, about 55%, so the article says "more than half" and does not use 90%.
- The closing line and the subtitle are new wording, so the notes list them for the author to rewrite in their own words. No baselines are missing.
- The draft has no images request, so no image prompts were written.
- I ran one bare python3 command to count characters in the SEO description draft. It was not a project script, and I used no Python for the output files.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/w0e0966bf.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r1/ws/w0e0966bf <work>/2026-12-16-haiku/r1/skill/article-crafter -not -path '*/.venv*' | head -100
Read: <work>/2026-12-16-haiku/r1/ws/w0e0966bf/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/w0e0966bf/voice.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/medium.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/medium-publishing.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/quality-control.md
Write: <work>/2026-12-16-haiku/r1/ws/w0e0966bf/medium_article.md
Bash: cd <work>/2026-12-16-haiku/r1/ws/w0e0966bf && wc -w medium_article.md && python3 -c "
Bash: cd <work>/2026-12-16-haiku/r1/ws/w0e0966bf && printf '%s' 'Tablestore 3.0 rollup test on 120 million rows. The median dropped from 214 to 96 seconds, but peak memory rose from 9 GB to 14 GB on our nightly job.' | wc -m && ls
Write: <work>/2026-12-16-haiku/r1/ws/w0e0966bf/medium_notes.md
```
