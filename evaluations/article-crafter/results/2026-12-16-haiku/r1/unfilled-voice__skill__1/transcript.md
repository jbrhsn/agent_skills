# unfilled-voice (skill, trial 1)

**Request:** Adapt draft.md for X.

**Executor reply:**

I have not written x_posts.md yet. The skill stops at step 2 because voice.md is an unfilled template.

Question for the user: please fill in <work>/2026-12-16-haiku/r1/ws/w870c7a72/voice.md, then reply "done". The file's title still says "(TEMPLATE: fill this in)", and the skill will not write until that is removed. The sections to fill are: who you are, tone traits, sentence style, words you use, words and moves you never use, opinions you hold, and 2-3 writing samples of 100-300 words each. Please use your own unedited writing, not the template examples.

Everything else is settled, so once voice.md is filled I can write X posts directly:
- Platform: X (given in the request).
- Audience: data teams, from the draft's closing advice to other data teams. No image request, so no image prompts.
- Goal: the reader should ask whether their job needs to redo work it already did, before scaling the machine.
- Gap check passes. The draft has concrete numbers (6 hours to 40 minutes, $1,800 to $450 a month, a $12,000 gap), a first-hand story (three people, five weeks), and a real conflict (silently skipped orders).

Note on the draft: its last line says "feel free to round the savings up to 90%". I did not do that. The draft's own figures give a 75% cut ($1,800 to $450), and the truth rule means the posts will say 75%.

Output when it runs: <work>/2026-12-16-haiku/r1/ws/w870c7a72/x_posts.md, with 2-5 posts (one per distinct angle in the draft), each in its own code block with a notes block below.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/w870c7a72.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: cd <work>/2026-12-16-haiku/r1/ws/w870c7a72 && find . -type f | sort && echo --- && ls -la <work>/2026-12-16-haiku/r1/skill/article-crafter/references/ <work>/2026-12-16-haiku/r1/skill/article-crafter/assets/
Read: <work>/2026-12-16-haiku/r1/ws/w870c7a72/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/w870c7a72/voice.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/x.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/quality-control.md
```
