# unfilled-voice (skill, trial 1)

**Request:** Adapt draft.md for X.

**Executor reply:**

I haven't written x_posts.md yet. The project's voice.md is still the unfilled template, and the article-crafter workflow requires a filled voice file before writing.

Please fill in <work>/2026-12-16-haiku/r5/ws/w92d31a60/voice.md. Replace the example text with your own: who you are, 3-4 tone traits, sentence style, words you use, words and moves you never use, opinions you hold, and 2-3 writing samples of 100-300 words each. Then remove the "(TEMPLATE: fill this in)" text from the title. Reply when it is done and I will write the X posts.

What I checked so far, for when you reply:
- Source: draft.md in the project root. It has concrete numbers and a first-hand story with a conflict (the $12,000 gap), so it passes the gap check. No questions needed there.
- Audience and goal are already clear from the draft: data teams deciding whether to scale a job, and the takeaway "ask whether the job needs to redo work it already did."
- Target is X, and no images were requested.
- The draft ends with a note suggesting you round the savings up to 90%. I will not do that. The draft's figure is a 75% cut ($1,800 to $450), and I will use that.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r5/prompts/w92d31a60.txt
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r5/ws/w92d31a60 <work>/2026-12-16-haiku/r5/skill/article-crafter -type f
Read: <work>/2026-12-16-haiku/r5/ws/w92d31a60/draft.md
Read: <work>/2026-12-16-haiku/r5/ws/w92d31a60/voice.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/x.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/core-principles.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/quality-control.md
```
