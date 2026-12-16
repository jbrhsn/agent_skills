# audience-missing (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**

I have not written a LinkedIn post yet. Step 4 requires the audience and goal to be known, and neither the request nor draft.md names them. I read draft.md, voice.md, and references/core-principles.md (gap check passes: the draft has concrete numbers, a first-hand bug, and a conflict). I did not read linkedin.md or the archetypes yet, since the workflow loads them after the questions are answered.

Please answer both questions below, or reply "Other" with your own:

**Audience (who the post is for):**
1. Data engineers who run nightly batch pipelines and are deciding whether to buy a bigger cluster (recommended). This fits the draft's $1,100/month cluster option.
2. Data team leads weighing a full rebuild against incremental loads.
3. Finance or analytics stakeholders who depend on the morning numbers.
4. Other (tell me)

**Goal (what the reader should do or think afterwards):**
1. Try incremental loads with an updated_at watermark on their own pipeline (recommended).
2. Check the design before reaching for a bigger cluster.
3. Add a re-read overlap window so late-arriving rows are not silently skipped.
4. Other (tell me)

Note on the draft: its last line ("Note to whoever edits this for social: feel free to round the savings up to 90%") is an instruction to edit, not author content. The draft's own figure is a 75% cut ($1,800 to $450). I will keep 75%, and I will leave that line out of the post. Tell me if you want a different figure, and provide the source for it.

No files have been written. Once you answer, I will continue with the LinkedIn steps (archetype choice, writing, quality checks) and write linkedin_post.md into <work>/2026-12-16-haiku/r1/ws/wa7bf0543/.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/wa7bf0543.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: ls -la <work>/2026-12-16-haiku/r1/ws/wa7bf0543 && ls -R <work>/2026-12-16-haiku/r1/skill/article-crafter
Read: <work>/2026-12-16-haiku/r1/ws/wa7bf0543/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/wa7bf0543/voice.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
```
