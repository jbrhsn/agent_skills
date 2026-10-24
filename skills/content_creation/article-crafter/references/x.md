# X (Premium) Playbook

Output: `x_post.md`. Publishable text only. Scope: single posts and X articles. Threads are not covered.

Reviewed October 2026. X publishes its ranking code and retunes the weights about monthly, so this file keeps the direction of the rules and leaves out the numbers.

Contents: How X ranks · Format · What to optimise for · First line · Short post · Long post · Article · Plain text · Tone · Quotability · Do not · Pre-save checklist

## How X ranks (why the rules below exist)

- The For You feed scores each post by the actions it predicts this particular reader will take. Sharing the post (copying its link or sending it by DM), replying, quoting, and following the author count far more than a like. A repost counts little.
- Negative feedback (report, mute, "not interested", block) outweighs many positive actions. A post that reaches readers who feel attacked or spammed loses more than it gains.
- A language model reads the text. Formula hooks, templated or AI-sounding lines, and engagement bait are scored as low quality.
- Posts leave For You after about 48 hours. There is no long tail: the post has to work on day one.
- X says link posts are not penalised. A post that exists only to send readers to a link still underperforms because it gives nothing on X itself.

## Format

Choose the format from the user's request, not from the draft:

| User asked for | Format | Target length | Hard max |
|----------------|--------|---------------|----------|
| Nothing specific (default) | Long post | 1,200-3,500 characters (about 200-600 words) | 25,000 characters |
| An X article, explicitly | Article | 800-1,500 words | — |
| A short post or tweet, explicitly | Short post | 100-280 characters, one idea | 280 characters |

Never ask which format to use, and never switch away from the long post unless the user explicitly asked. If the draft has more material than a long post can hold, keep the long post and cut to the strongest thread of the argument. If the draft supports less than the target, write less; never pad. State the chosen format in the final chat message only.

## What to optimise for (in this order)

1. **Forwardable:** a reader would copy the link or DM it to one named person ("my cofounder needs this"). It makes sense when screenshotted without context.
2. **Room for a substantive reply:** a debatable claim, a missing piece, or the part the author is unsure about, taken from the draft. Never ask for replies.
3. **A reason to follow:** the post makes the next one worth seeing, for example one chapter of an ongoing build or experiment. Use this only if the draft has it.
4. **No negatives:** nobody outside the author's field could read it as an attack, spam, or bait.

Likes are a side effect. Do not write for them.

## First line (every format)

- Line 1 is the most interesting true, specific thing in the draft: an outcome, a number inside a sentence, a named tool, or a surprising observation. Specific beats clever.
- Write it as a full sentence. Do not open with a bare number or fragment ("$12,000."), all-lowercase text, a question, or setup.
- No hook formulas ("Here's what nobody tells you", "X is dead"). The first specific fact is the hook.

## Short post

- One idea in 1-4 short lines: line 1 is the specific claim, lines 2-3 give the proof or the twist, and an optional line 4 gives the open edge (what the author is unsure of, or a precise question they want answered).
- Count characters before saving. 280 is a hard limit, including spaces and line breaks.
- Pick the shape the draft supports:

| Shape | Skeleton | Earns |
|---|---|---|
| Field observation | Did X for some time. Result: a number. The surprise: Y. | Replies, follows |
| Number plus caveat | A metric went from A to B. The honest part: what is fragile. | Trust, follows |
| Sharp disagreement | Common advice is X. In my experience Y, because of evidence. | Replies, quotes |
| Save-list | N specific things the author actually uses for a job, including one non-obvious pick | Shares, bookmarks |
| Mishap | A real, specific failure, told plainly | Replies, shares |
| Named pattern | A name for a behaviour, with first-hand evidence. Use only if the draft names it. | Quotes, shares |

- No link unless the draft requires one.

## Long post

Only about the first 280 characters show before "Show more". That part must work as a complete short post and give a reason to tap.

1. **Above the fold (at most ~280 characters):** the outcome or claim, what was at stake, and the promise of the how or the why. The first line is at most about 20 words.
2. **Context (2-3 lines):** the situation, the constraint, what was at stake.
3. **Body:** 3-6 short sections, each one concrete step or insight carrying the draft's specifics (tools, numbers, mistakes).
4. **The turn:** what went wrong or surprised the author. This is where trust is built; include it whenever the draft has one.
5. **Close:** one line someone could screenshot, optionally followed by one genuine open question.

Pick the type by what the draft is: a teardown (how something works, with the author's measurements), a build-log chapter (one decision, its numbers, its consequences), a field guide (what the author learned doing something many times), or an essay around a named idea (only with first-hand evidence).

Short lines and a blank line between ideas. Use a short list only for parallel items.

## Article

- Title: specific and bold, under ~60 characters.
- Open with the hook in the first 2 sentences, then the promise.
- `##` subheads, short sections, one idea each.
- Heavier on opinion and clarity than Medium; lighter on background. Cut caveats that do not change the conclusion.
- End with one memorable line or takeaway, not a recap.

## Plain text

X posts do not render Markdown, and pasted syntax shows up as literal characters. In posts, write no `**bold**`, `#` headers, or `[text](url)` links; write any URL bare. Plain `-` list lines are fine. Articles are the exception: keep their `##` subheads.

## Tone

- Prefer awe ("this should not have worked"), amusement, and useful anxiety ("this will bite you in production") to anger.
- Disagree with ideas inside the author's field, backed by the draft. Never dunk on a person or a group.

## Quotability

- Include 1-2 lines that survive being screenshotted: short, concrete, complete without context.
- These lines must express the draft's own idea, not a slogan added for effect.

## Do not

- Use hashtags, emoji strings or emoji bullets, "A thread 🧵", or a numbered thread structure unless the user asks for a thread.
- Use engagement bait: "Thoughts?", "Agree?", "Repost if you agree", "Follow for more", or tagging people for reach.
- Use AI cadence: "Here's the thing:", "Let that sink in", "Read that again".
- Write a teaser whose point is behind a link, or paste the draft as a blog post that opens with background.

## Pre-save checklist

- [ ] The format matches the request (long post unless the user asked otherwise)
- [ ] Line 1 is the most interesting true specific from the draft, as a full sentence
- [ ] One idea, and someone would forward it to a named person
- [ ] There is real room for a substantive reply, without asking for one
- [ ] No hashtags, bait, hook formula, or AI-sounding phrase
- [ ] Nobody outside the author's field could read it as an attack
- [ ] Long post: the first ~280 characters work alone and give a reason to tap "Show more"
- [ ] Short post: at most 280 characters, counted
- [ ] Post is plain text with no Markdown syntax
