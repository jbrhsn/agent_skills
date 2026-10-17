# Platform Profile: LinkedIn

Every LinkedIn-specific fact and rule the stages rely on. Core stages point here by section number (§1–§10). **Last verified: October 2026.** Platform behaviour changes; if a spec looks wrong, trust a live preview over this file.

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
| Post max | 3,000 characters | Media doesn't count |
| "See more" fold, mobile | ~140 characters (~2–3 lines) | Line-based: blank lines pull the cut earlier |
| "See more" fold, desktop | ~210 characters | |
| Comment max | 1,250 characters | |

Design for mobile; most usage is mobile. Pixel-width heuristics (wide letters like "W" take more space than "I") are plausible but unconfirmed. Always preview.

## 2. Formats

| Format | Choose when | Notes |
|---|---|---|
| Text only | The words carry it (story, hot take) | Fine. Don't add a visual for its own sake |
| Single image | One idea, one visual (contrast, proof, metaphor) | Portrait 4:5 fills the mobile feed |
| Carousel (PDF document post) | Framework, steps, breakdown, data | Highest reading-time format; one idea per slide |
| Video | User on camera, demo | Captions burnt in; hook in first 2 seconds |

## 3. Structure overrides

- Use the short-form templates in [structure](../structure.md) as written.
- 1–3 sentences per paragraph; blank line between paragraphs.
- Length follows depth. One large dataset found 500–1,000 characters had the best median engagement rate; longer posts work when every line earns reading time. Never pad. Hard cap: 3,000 characters.

## 4. Hook unit

Everything the reader sees before "see more":

| Post type | Hook = |
|---|---|
| Text only | Opening text up to the fold (~140 chars mobile) |
| Single image | Opening text (~2–3 lines) + the image |
| Carousel | First ~2 lines + the entire first slide |
| Video | First ~3 caption lines + spoken opening + first frames |

Single-line bomb format: follow the line with two blank lines so line 2 isn't pulled above the fold.

## 5. CTA and links

- CTA actions: save (authority), comment with their own experience (growth, personal), visit profile / follow (growth), DM / book / click (conversion).
- No engagement bait ("Agree?", "Comment YES", "Like if…"); LinkedIn has said it filters it.
- External links: only if essential; the post must deliver full value without them. See §9.

## 6. Hashtags, tags and mentions

- 0–3 hashtags, or none; put topic keywords in the text instead.
- Tag only people genuinely relevant and likely to respond.

## 7. Visual specs

### Images

| Type | Size | Ratio |
|---|---|---|
| Single image (recommended) | 1080×1350 | 4:5 portrait, fills more of mobile feed |
| Single image (safe) | 1200×1200 | 1:1 |
| Landscape (avoid) | 1200×627 | Shrinks on mobile |
| Text safe zone | Centre ~80% | Edges can crop |

### Carousel (document post)

| Item | Value |
|---|---|
| File | PDF (recommended) |
| Page size | 1080×1350 or 1080×1080; same for all pages |
| Max file | 100 MB (keep small for fast load) |
| Practical length | 5–12 slides |
| Text | ~30pt+, under ~50 words per slide |

Uploading separate images makes a grid, not a swipeable carousel.

Carousel planning:
1. Slide 1 = hook: big headline, reason to swipe (arrow or promise).
2. One idea per slide; under ~50 words; large text (~30pt+ at 1080 width).
3. Middle slides follow the body's structure.
4. Last slide: summary worth saving + CTA.
5. Same dimensions on every page.
6. Output a slide-by-slide outline (headline + body text + visual note per slide).

For carousel image prompts, use the carousel blocks in [image-prompt-template](../../assets/image-prompt-template.md).

### Video

Vertical (9:16) or square (1:1). Captions burnt in. Hook in the first 2 seconds.

## 8. Extra anti-slop and policy

- The negation pivot ("It's not about X, it's about Y") is a pattern LinkedIn named for demotion; treat it as a hard fail here.
- No bold-Unicode text (𝗹𝗶𝗸𝗲 𝘁𝗵𝗶𝘀); it breaks screen readers and search.

## 9. Distribution facts

Use as direction, not recipe. Anyone claiming an exact formula is guessing.

| Topic | Status (Oct 2026) | Writing rule |
|---|---|---|
| External links | Contested. Correlated with lower reach; one large study found company pages hit hardest and personal profiles roughly neutral; LinkedIn says no intentional penalty | Post must deliver full value without the link |
| Hashtags | Data suggests few/none gets more impressions | 0–3, or none; use topic keywords in the text |
| Engagement bait | LinkedIn says it's filtering it | No "Comment YES", "Agree?" |
| AI slop | Member flag + classifiers since July 2026; reduced out-of-network distribution | Specifics, user's voice, anti-slop pass |
| Feed ranking | LLM-based retrieval + sequential ranking since March 2026; reads members' interaction history | Specific, on-topic, consistent with author's profile |
| Dwell and comments | Widely reported as stronger signals than reactions | Earn reading time; invite substantive comments |
| "Golden hour", "edit within 10 min kills reach", "first 40–50 words decide" | Unverified | Don't build rules on them |

## 10. Validator profile

`--platform linkedin`. Checks the 3,000-character cap, the ~140-character mobile fold preview, 0–3 hashtags, placeholders and anti-slop patterns.
