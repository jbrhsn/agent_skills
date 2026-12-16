# Virality review: Have you ever thought about whether your data pipeline is doing too much work?

**Post:** linkedin_post.md

**Platform:** LinkedIn

**Rating:** 2/10, Not ready

**Built for:** Mixed (A17, problem, solution, proof, reframe), inferred from the post

**What this measures:** how much of what the platform research links to reach this post already has. It is not a forecast of views.

## Scorecard

| Component | Rating | Evidence |
|---|---|---|
| Hook | Weak | "Have you ever thought about whether your data pipeline is doing too much work?" |
| Follow-through | Weak | "the results were great." |
| Tension | Weak | "Instead of rebuilding everything every night" |
| Substance | Weak | "Runtime went from 6 hours to 40 minutes and costs went down a lot." |
| Proof and limits | Weak | "Runtime went from 6 hours to 40 minutes and costs went down a lot." |
| Shareability | Weak | "It was a great learning experience for the whole team." |
| Quotable turn | Missing | absent |
| Close | Weak | "Thoughts?" |
| Archetype fit | Weak | "Instead of rebuilding everything every night, we switched to incremental loads." |
| Platform format | Weak | "#DataEngineering #ETL #BigData" |

**Points:** 4.5/20

**Reach-killers:**
- A question as the first line: "Have you ever thought about whether your data pipeline is doing too much work?"
- Engagement bait: "Thoughts?"
- Hashtags that voice.md does not list: "#DataEngineering #ETL #BigData"

## What works

- None of the ten components is Strong.

## What is missing

- **Quotable turn:** absent. The post has no line a reader could repeat back, and its closing line is generic.

## Improvements

1. **Hook** (Ready): reach-killer. The first line is a question, and voice.md bans question openers. Fix: "For three years our nightly job rebuilt every sales table from scratch."
2. **Close** (Ready): reach-killer. "Thoughts?" is engagement bait. Fix: cut it.
3. **Platform format** (Ready): reach-killer. The three hashtags are not in voice.md. Fix: cut all three.
4. **Proof and limits** (Ready): unused draft material. The draft tells what nearly went wrong and states a catch of the author's own result, and the post has neither. This also repairs Archetype fit, whose before-and-after skeleton calls for what failed. Fix: after the runtime line, add "It was not clean. In week two we found that orders edited after midnight in another time zone arrived with an older updated_at and were silently skipped. Finance caught it: a $12,000 gap in one region's daily total. We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID. That overlap costs us about 4 minutes per run."
5. **Follow-through** and **Tension** (Ready): the second line says "the results were great" and names no stakes. Fix: make this the second line: "Twice in one month it ran late and the 8 a.m. revenue numbers were yesterday's."
6. **Substance** (Ready): "costs went down a lot" has no figure, though the draft gives two. Fix: replace "costs went down a lot" with "Compute cost dropped from $1,800 to $450 a month, a 75% cut." and add "Each run only processes rows that changed since the last successful run, tracked by an updated_at watermark."
7. **Quotable turn** (Ready), also repairs Shareability: the post has no line to repeat, and no reason for a named reader to forward it. Fix: replace "It was a great learning experience for the whole team." with "Before you scale the machine, ask whether the job needs to redo work it already did."

## Shareability

Not yet: no line in the post gives a named reader a reason to send it on. The only concrete proof is the runtime figure, and the close is generic. Once the Ready fixes land, the cost cut and the time-zone catch give a data lead a reason to forward it to whoever owns their nightly job.

## Metric to watch

Reactions plus comments as a share of followers at 24 hours; in the small-account sample, 5% was good and 15% a breakout.
