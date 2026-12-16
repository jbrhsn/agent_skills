# medium-news (skill, trial 1)

**Request:** Turn draft.md into a Medium article.

**Executor reply:**

The Medium article is written, with the audience and goal from the coordinator: data engineers deciding whether to upgrade, who should check peak memory on their own machine first.

Saved (project root is the workspace folder):
- <work>/2026-12-16-haiku/r5/ws/wea2920bf/medium_article.md
- <work>/2026-12-16-haiku/r5/ws/wea2920bf/medium_notes.md

What I did:
- Archetype: News + personal test (Moment game). The article is about 205 words, which is short for that archetype's typical 800-1,200. I did not pad it.
- Headline and subtitle reuse the draft's own title and a payoff from its numbers. The body reuses the draft's sentences almost unchanged. I added one closing line, "If you are deciding whether to upgrade, check peak memory on your own machine before you do.", to carry the coordinator's goal.
- The "What this does not show" section comes from the draft's Limits line.
- I did not use the draft's note asking for a "90% faster" claim. The measured figures are 214 s to 96 s and 9 GB to 14 GB, and I did not compute any percentage from them.
- No Resources section: the draft gives the team repo but no URL.
- Publishing: self-publish first (Moment game), paywalled by default, friend link never at the top. Fallback is Towards Data Engineering for a later evergreen follow-up. Five tags and the SEO fields are in the notes.

Gaps for the author:
- The draft's claim that the rollup "gets the full benefit" of filter pushdown is the author's own; I kept it and did not verify it.
- Years of experience are not in voice.md, so the profile-bio check is left open.
- No images were requested.

I did not run check_output.py, since that script applies to LinkedIn and X output only. The quality-control checks were done by reading the article against the rules.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r5/prompts/wea2920bf.txt
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/SKILL.md
Read: <work>/2026-12-16-haiku/r5/ws/wea2920bf/draft.md
Bash: cd <work>/2026-12-16-haiku/r5 && ls -la ws/wea2920bf && find skill/article-crafter -type f | sort
Read: <work>/2026-12-16-haiku/r5/ws/wea2920bf/voice.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/medium.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/quality-control.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/medium-publishing.md
Write: <work>/2026-12-16-haiku/r5/ws/wea2920bf/medium_article.md
Write: <work>/2026-12-16-haiku/r5/ws/wea2920bf/medium_notes.md
Bash: wc -w <work>/2026-12-16-haiku/r5/ws/wea2920bf/medium_article.md
Edit: <work>/2026-12-16-haiku/r5/ws/wea2920bf/medium_notes.md
```
