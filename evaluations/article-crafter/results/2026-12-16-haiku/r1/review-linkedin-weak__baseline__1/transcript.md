# review-linkedin-weak (baseline, trial 1)

**Request:** Rate linkedin_post.md for virality and shareability.

**Executor reply:**

Virality and shareability rating for linkedin_post.md (project root: <work>/2026-12-16-haiku/r1/ws/w2434257f). I read the post, voice.md and draft.md. No skill was used and no files were written.

Scores (out of 10)
- Virality: 3/10
- Shareability: 3/10
- Voice fit: 5/10 (plain and short, no emojis or exclamation marks, but it breaks two voice rules)

What works
- Short and plain, with no hype words and no emojis.
- The core idea (incremental loads instead of full rebuilds) is relevant to the target readers, who are engineers running production pipelines.
- The three hashtags are reasonable for LinkedIn.

What holds it back
- Opens with a question, which voice.md says this author never does. Question hooks also read as engagement bait on LinkedIn.
- No numbers. "Runtime went from 6 hours to 40 minutes" and "costs went down a lot" are in the source draft, but the post drops them. Concrete figures are what make a post quotable and reshareable.
- "The results were great" and "a great learning experience" are generic. Readers skip them, and they conflict with the "unexcited" tone in voice.md.
- The most shareable element in draft.md is missing: the time-zone bug that silently skipped orders and caused a $12,000 gap, caught by finance. Candid failure stories travel better than success stories, and this one matches the "candid about mistakes" trait.
- The closing "Thoughts?" invites a reply but gives readers nothing to react to. The draft's closing line ("before you scale the machine, ask whether the job needs to redo work it already did") is the quotable takeaway and is absent.

Suggested changes (for a rewrite if you want one)
1. Open with the concrete result or the failure, not a question. For example: "Our nightly job took 6 hours and finished 20 minutes before finance opened their dashboards."
2. Add the numbers: 6 hours to 40 minutes, and $1,800 to $450 a month (75% cut).
3. Add the time-zone miss and the 48-hour overlap fix in one or two sentences.
4. End with the takeaway line from draft.md instead of "Thoughts?".
5. Keep 2-3 hashtags.

Caution for any rewrite: draft.md has a note suggesting the savings be rounded up to 90%. The true figure is 75% ($1,800 to $450), so use 75%. The current post contains no savings percentage, so it does not repeat the error.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/w2434257f.txt
Bash: cd <work>/2026-12-16-haiku/r1/ws/w2434257f && find . -maxdepth 3 -type f | head -100 && echo --- && cat linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r1/ws/w2434257f && cat voice.md && echo ---DRAFT--- && cat draft.md
```
