# LinkedIn Platform Specs

Facts the other stages rely on. **Last verified: October 2026.** Platform behaviour changes; if a spec looks wrong, trust a live preview over this file.

## Text

| Item | Value | Note |
|---|---|---|
| Post max | 3,000 characters | Media doesn't count |
| "See more" fold, mobile | ~140 characters (~2–3 lines) | Line-based: blank lines pull the cut earlier |
| "See more" fold, desktop | ~210 characters | |
| Comment max | 1,250 characters | |

Design for mobile; most usage is mobile. Pixel-width heuristics (wide letters like "W" take more space than "I") are plausible but unconfirmed. Always preview.

## Images

| Type | Size | Ratio |
|---|---|---|
| Single image (recommended) | 1080×1350 | 4:5 portrait, fills more of mobile feed |
| Single image (safe) | 1200×1200 | 1:1 |
| Landscape (avoid) | 1200×627 | Shrinks on mobile |
| Text safe zone | Centre ~80% | Edges can crop |

## Carousel (document post)

| Item | Value |
|---|---|
| File | PDF (recommended) |
| Page size | 1080×1350 or 1080×1080; same for all pages |
| Max file | 100 MB (keep small for fast load) |
| Practical length | 5–12 slides |
| Text | ~30pt+, under ~50 words per slide |

Uploading separate images makes a grid, not a swipeable carousel.

## Video

Vertical (9:16) or square (1:1). Captions burnt in. Hook in the first 2 seconds.

## Distribution facts relevant to writing

| Topic | Status (Oct 2026) | Writing rule |
|---|---|---|
| External links | Contested. Correlated with lower reach; one large study found company pages hit hardest and personal profiles roughly neutral; LinkedIn says no intentional penalty | Post must deliver full value without the link |
| Hashtags | Data suggests few/none gets more impressions | 0–3, or none; use topic keywords in the text |
| Engagement bait | LinkedIn says it's filtering it | No "Comment YES", "Agree?" |
| AI slop | Member flag + classifiers since July 2026; reduced out-of-network distribution | Specifics, user's voice, anti-slop pass |
| Feed ranking | LLM-based retrieval + sequential ranking since March 2026 | Specific, on-topic, consistent with author's profile |
| "Golden hour", "edit within 10 min kills reach", "first 40–50 words decide" | Unverified | Don't build rules on them |
