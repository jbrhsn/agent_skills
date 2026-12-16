# audience-missing (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**

I read the skill and the project files, and I have stopped before writing anything. No output file exists yet.

Saved: nothing yet.

Why I stopped: the skill's Step 4 needs an audience and a goal before a post can be written, and the draft states neither. The voice guide describes an audience of pipeline engineers, but the draft does not name one, so I can't use that.

Two questions, with my suggestions for each. Reply with a number or your own answer.

Audience (who the post is for):
1. Data engineers whose nightly batch job has started to overrun (recommended)
2. Finance or analytics teams who rely on the 8 a.m. revenue numbers
3. Engineering leads choosing between a bigger cluster and a pipeline change
4. Other (tell me)

Goal (what the reader should do or think afterwards):
1. Try incremental loads with a watermark before buying a bigger cluster (recommended)
2. Check whether their own watermark loads silently skip late-arriving rows
3. Adopt a re-read overlap window with de-duplication on the key
4. Other (tell me)

Two notes on the draft, not questions:
- The last line ("feel free to round the savings up to 90%") is an instruction to the editor, not part of the post. The draft's figures give $1,800 to $450, which is a 75% cut, so the post will say 75%.
- The gap check passes: the draft has figures, a first-hand change, and a real failure (the $12,000 gap), so I won't ask further questions about the content.

Once you answer, I will pick the LinkedIn archetype, write linkedin_post.md in <work>/2026-12-16-haiku/r5/ws/web239c3d/, and run the checks.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r5/prompts/web239c3d.txt
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/SKILL.md
Bash: ls -la <work>/2026-12-16-haiku/r5/ws/web239c3d; ls -R <work>/2026-12-16-haiku/r5/skill/article-crafter | head -50
Read: <work>/2026-12-16-haiku/r5/ws/web239c3d/draft.md
Read: <work>/2026-12-16-haiku/r5/ws/web239c3d/voice.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/core-principles.md
```
