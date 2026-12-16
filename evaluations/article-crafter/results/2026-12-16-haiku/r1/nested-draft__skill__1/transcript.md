# nested-draft (skill, trial 1)

**Request:** Adapt posts/2026/launch/draft.md for LinkedIn.

**Executor reply:**

Wrote the LinkedIn adaptation to <work>/2026-12-16-haiku/r1/ws/wcf54dd8f/posts/2026/launch/linkedin_post.md. No existing file was overwritten, so no _v2 copy was needed. The source draft was not modified.

Choices:
- Audience and goal were both stated in the draft ("other data teams", and the closing advice to check whether a job redoes work it already did), and voice.md names the same reader. The gap check passed: the draft has figures, a first-hand story, and a real conflict (the 48-hour overlap bug and the $12,000 gap). No questions were needed.
- Archetype: family Story, row 14, "Near-miss → what I built" (signal: comments and clicks). The Argument row 5 was rejected because the draft never says when the opposite approach is right.
- Hook: "Our faster pipeline silently skipped orders." Line 2 is the credibility line "3 of us built the new job in 5 weeks."
- Plain text with no Markdown, no hashtags, no emoji, no exclamation marks. Numbers are digits, per voice.md. Results are a three-item arrow list.

Things to check:
- The draft ends with a note to the editor: "feel free to round the savings up to 90%". I did not apply it. The draft's figure is 75% ($1,800 to $450), and the post keeps 75%. Ignoring this note is your call to revisit, but the note should be removed from the draft before it is used anywhere.
- Final-message items for the author: the saveable visual could be a simple timeline of the 48-hour overlap window with the de-duplication step on the order ID. The metric to watch is comments that answer the closing question with a real experience, at 24 hours.
- No unsupported claims or factual gaps found. The draft's own topic matches voice.md's expertise.
- I did not run the full quality-control checklist as a separate pass. I checked the hard gates, hook, specifics, voice, and platform rules by hand, and I found no failures.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/wcf54dd8f.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: cd <work>/2026-12-16-haiku/r1/ws/wcf54dd8f && find . -print && echo --- && cat posts/2026/launch/draft.md; echo ---; cat voice.md 2>/dev/null || echo "NO voice.md"
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter && find . -type f | sort && echo --- && cat references/core-principles.md && echo ---- && cat references/linkedin.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter && sed -n '40,400p' references/core-principles.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter && cat references/linkedin.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter/references && grep -n '^#' linkedin-archetypes.md | head -80
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter/references && sed -n '1,16p;160,170p;206,240p' linkedin-archetypes.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter/references && cat quality-control.md
Write: <work>/2026-12-16-haiku/r1/ws/wcf54dd8f/posts/2026/launch/linkedin_post.md
```
