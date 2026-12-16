# Virality review: Have you ever thought about whether your data pipeline is doing too much work?

**Post:** linkedin_post.md

**Platform:** LinkedIn

**Rating:** 2.5/10, Not ready

**Built for:** Mixed signal (A17, Problem, solution, proof, reframe), audience data engineers, inferred from the post

**What this measures:** how much of what the platform research links to reach this post already has. It is not a forecast of views.

## Scorecard

| Component | Rating | Evidence |
|---|---|---|
| Hook | Weak | "Have you ever thought about whether your data pipeline is doing too much work?" |
| Follow-through | Weak | "the results were great." |
| Tension | Weak | "Instead of rebuilding everything every night, we switched to incremental loads." |
| Substance | Weak | "costs went down a lot." |
| Proof and limits | Weak | "Runtime went from 6 hours to 40 minutes" |
| Shareability | Weak | "Runtime went from 6 hours to 40 minutes" |
| Quotable turn | Weak | "It was a great learning experience for the whole team." |
| Close | Weak | "Thoughts?" |
| Archetype fit | Weak | "We recently made some changes to how our nightly job works" |
| Platform format | Weak | "#DataEngineering #ETL #BigData" |

**Points:** 5/20

**Reach-killers:**
- Question opener: "Have you ever thought about whether your data pipeline is doing too much work?"
- Engagement bait: "Thoughts?"
- Hashtags that voice.md does not list: "#DataEngineering #ETL #BigData"
- Claim the draft does not hold: "It was a great learning experience for the whole team."

## What works

- **Proof:** "Runtime went from 6 hours to 40 minutes" is the only before and after pair in the post, and it is concrete. No component rated Strong.

## What is missing

- **Hook and follow-through:** the first line is a question, and the second line states no cost, objection, or stake.
- **Tension:** the problem and its cost are implied, never named in words.
- **Substance:** "costs went down a lot" is a generic statement where the draft gives exact figures.
- **Proof and limits:** the post gives no limit or catch of the result, although the draft names one.
- **Quotable turn:** no line the reader could repeat. The closing line is generic.
- **Close:** the only ask is engagement bait.

## Improvements

1. **Hook** (reach-killer: question opener) (Ready): the first line is a question, which voice.md bans. Fix: "For three years our nightly job rebuilt every sales table from scratch."
2. **Close** (reach-killer: engagement bait) (Ready): "Thoughts?" is bait. Fix: cut the line and end on the turn line in item 4.
3. **Platform format** (reach-killer: hashtags) (Ready): voice.md lists no hashtags, and the LinkedIn file adds none by default. Fix: cut the hashtag line.
4. **Quotable turn** (reach-killer: claim not in the draft) (Ready): "It was a great learning experience for the whole team." is not in the draft. Fix: replace it with "What I would tell other data teams: before you scale the machine, ask whether the job needs to redo work it already did."
5. **Tension** (unused draft material: what went wrong) (Ready): the draft says what went wrong, and the post does not. Fix: after the results, add "In week two we found that orders edited after midnight in another time zone arrived with an older updated_at and were silently skipped. Finance caught it: a $12,000 gap in one region's daily total."
6. **Proof and limits** (unused draft material: the fix's cost) (Ready): the draft states what the fix costs, and the post omits it. Fix: add "We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID. That overlap costs us about 4 minutes per run."
7. **Follow-through** (Ready): line 2 raises no stake. Fix: "By last March it took 6 hours and finished at 7:40 a.m., twenty minutes before the finance team opened their dashboards."
8. **Substance** (Ready): "costs went down a lot" is generic, and the draft gives the figures. Fix: "Compute cost dropped from $1,800 to $450 a month, a 75% cut."

The limit of 8 is reached. Archetype fit and Shareability have no item. Items 1, 5, and 7 together give the A17 problem, solution, proof, and reframe skeleton the draft can fill.

## Shareability

Not yet: the post gives no lesson a reader could forward to a colleague, and its one concrete figure is not framed as a surprise. The Ready fixes in items 5 to 8 add the draft's failure story, its cost, and its turn line, which give a forwardable lesson.

## Metric to watch

Reactions plus comments as a share of followers at 24 hours (Mixed signal, per linkedin.md).
