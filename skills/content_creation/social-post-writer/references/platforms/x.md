# Platform Profile: X (Twitter)

Every X-specific fact and rule the stages rely on. Core stages point here by section number (§1–§10). **Last verified: October 2026.** Default assumption: the user has **X Premium** (long posts allowed). If the user says they're on a free account, apply the free limits in §1. Trust a live preview over this file.

## Contents
1. Specs
2. Formats
3. Structure overrides
4. Hook unit
5. CTA and links
6. Hashtags, tags and mentions
7. Visual specs
8. Extra anti-slop and policy
9. Distribution facts
10. Validator profile

## 1. Specs

| Item | Value | Note |
|---|---|---|
| Post max, free | 280 characters (weighted) | Applies to every post in a thread |
| Post max, Premium | 25,000 characters (weighted) | Bold and italic available; one older help page says 4,000, treat as stale |
| "Show more" fold | ~280 characters | Third-party sources only; long posts truncate in the timeline |
| Weighted counting | URL = 23; emoji, CJK and most non-Latin code points = 2; Latin text = 1 | X's documented counting rules |
| Alt text | Up to 1,000 characters per image | |

## 2. Formats

| Format | Choose when | Rules |
|---|---|---|
| Single post | One sharp claim with one receipt | ≤280 characters even on Premium; the whole post is the hook |
| Long post (Premium) | A story or argument that needs 500–2,500 characters but not headings | The first ~280 characters must state the tension on their own; the rest pays it off |
| Thread | Framework, steps, case study, listicle | 4–12 posts; each post stands alone and makes one point; post 1 is the hook; one media post in the middle; last post holds the CTA |
| Article (Premium) | Deep dive with sections (1,000+ words) | Use the long-form branch in [structure](../structure.md) and the title tests in [hook](../hook.md) §6b; cover image specs are unverified, so check the editor |

Default to a thread for Authority content and a single or long post for Growth and Personal content.

## 3. Structure overrides

- Short-form templates from [structure](../structure.md) apply. For a thread, map each skeleton slot to one post (see structure "X thread mapping").
- Write threads with posts separated by a line containing only `---`. The validator splits on it.
- Sentences shorter than LinkedIn; 1–2 sentences per paragraph inside a long post.
- Don't number posts ("1/", "2/12") unless the user wants it; if used, never number the hook post alone.
- Every thread post must make sense if it's the only one a reader sees (posts get quoted and surfaced individually).

## 4. Hook unit

| Format | Hook = |
|---|---|
| Single post | The entire post (+ its image) |
| Long post | The first ~280 characters (+ its image) |
| Thread | Post 1 (+ its image); post 2 must justify opening the thread |
| Article | Title + cover + the post that shares it |

## 5. CTA and links

- Replies are among the strongest ranked actions. The CTA asks for experience or a counter-case: "What's the one you'd add?", "Where has this failed for you?"
- No engagement bait ("RT if…", "Like if…", "Follow for more"). Negative feedback ("not interested", mute, block, report) is weighted heavily against a post.
- Links: the post must deliver full value without one. If a link is essential, put it in the first reply and say so in the output notes.

## 6. Hashtags, tags and mentions

- 0–2 hashtags, or none; never in the hook post. Put topic keywords in the text instead.
- Mention (@) only people genuinely relevant. A post that starts with an @handle is treated as a reply in some views; don't start a post with one.

## 7. Visual specs

| Type | Size | Ratio |
|---|---|---|
| Single image (recommended) | 1200×675 | 16:9 landscape, full preview in timeline |
| Single image (safe) | 1200×1200 | 1:1 |
| Portrait | 1080×1350 | 4:5; may crop in some timeline views, check preview |
| Max image file | 5 MB (JPG, PNG, WebP) | |
| Text safe zone | Centre ~80% | |

- Always write alt text: describe what's visible; repeat any text that appears in the image; skip "image of".
- No PDF carousels on X. For a framework, use a thread with one image per key step, or a single summary image.
- Video: 16:9 or 1:1; captions burnt in; hook in the first 2 seconds.

## 8. Extra anti-slop and policy

| Tell | Example |
|---|---|
| Thread announcer | "A thread 🧵", "🧵👇", "Thread:" as the opener |
| Bookmark bait | "Bookmark this.", "Save this for later." |
| Follow bait | "Follow me for more", "Follow @me for daily…" |
| Hype openers | "This is huge.", "Holy sh*t.", "BREAKING:" (unless it's real news the user sourced) |
| Number-only openers | "10 lessons:" with no claim attached |
| Reply-guy filler | "Great thread!", "This 👆", "100%" (when drafting replies) |

## 9. Distribution facts

xAI open-sourced the Grok-based recommender ([xai-org/x-algorithm](https://github.com/xai-org/x-algorithm)). Use as direction; weights quoted by blogs vary and are not official.

| Topic | Status (Oct 2026) | Writing rule |
|---|---|---|
| Ranked actions | Verified in source: predicted favorite, reply, repost, quote, share, link/profile/photo clicks, dwell time, follow author | Earn replies and dwell, not just likes |
| Negative signals | Verified in source: not interested, mute, block, report, "not dwelled" carry negative weight | No bait; one clear claim per post |
| Author diversity | Verified in source: each extra post by the same author in a feed is decayed | Don't flood; one strong thread beats five posts |
| Out-of-network | Verified in source: non-followed authors are discounted | Write for a defined reader who will engage, not everyone |
| External links | Penalty widely claimed (30–90%), not hard-coded in the open-source ranker | Full value without the link; link in reply |
| Hashtags | Third-party: few or none perform best | 0–2 |
| Exact weights ("a reply = 27 likes") | Unverified blog analyses | Don't build rules on them |

## 10. Validator profile

`--platform x` (Premium, 25,000-character cap per post) or `--platform x --x-tier free` (280 per post). Splits threads on `---` lines, counts weighted characters per post, previews the ~280-character fold of post 1, checks 0–2 hashtags, placeholders and anti-slop patterns including thread announcers.
