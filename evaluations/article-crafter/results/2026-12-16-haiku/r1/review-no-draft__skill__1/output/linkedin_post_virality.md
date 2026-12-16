# Virality review: We cut our warehouse bill massively last quarter

**Post:** linkedin_post.md

**Platform:** LinkedIn

**Rating:** 4.5/10, Needs work

**Built for:** Mixed (A17, Problem, solution, proof, reframe), inferred from the post. The post names no audience or goal, and voice.md places the author's readers as data engineers who run pipelines in production.

**What this measures:** how much of what the platform research links to reach this post already has. It is not a forecast of views.

## Scorecard

| Component | Rating | Evidence |
|---|---|---|
| Hook | Present | "We cut our warehouse bill massively last quarter" (concrete nouns, no figure) |
| Follow-through | Present | "The trick was boring: stop recomputing tables that had not changed." |
| Tension | Weak | "We cut our warehouse bill massively" (the cost is implied, never stated in words) |
| Substance | Weak | "Most of our models turned out to be skipping most days." (no figures, no named tool) |
| Proof and limits | Missing | absent |
| Shareability | Present | "Before you buy more compute, count how many of your jobs redo yesterday's work." |
| Quotable turn | Strong | "Before you buy more compute, count how many of your jobs redo yesterday's work." |
| Close | Weak | "Thoughts?" |
| Archetype fit | Weak | "We added a change check before every model run." (A17 expects a before-and-after with figures) |
| Platform format | Weak | "#DataEngineering #FinOps" |

**Points:** 9/20

**Reach-killers:**
- "Thoughts?" is engagement bait.
- "#DataEngineering #FinOps" are hashtags that voice.md does not list.
- "We cut our warehouse bill massively" is a hype claim with no figure, and line 3 does not qualify it.

## What works

- **Quotable turn:** "Before you buy more compute, count how many of your jobs redo yesterday's work.": it gives the reader one action they can repeat and take to their own jobs.
- **Follow-through:** "The trick was boring: stop recomputing tables that had not changed.": it opens a loop that lines 4 to 5 answer right after the fold.
- **Shareability:** a reader can run the count on their own jobs, so the post is useful to pass to a team lead.

## What is missing

- **Proof and limits:** no figure for the bill before or after, no period, and no limit of the change check. Without these the lead claim cannot be checked, and it costs credibility with the senior readers this post is written for.
- **Substance:** "Most" and "most days" stand in for numbers. Each one costs the post its concrete detail.
- **Tension:** the cost of the problem is never stated in words. The reader has to infer that the bill was the pain.

## Improvements

1. **Reach-killer: "Thoughts?"** (Ready): it asks for a reaction with no question the reader can answer from experience. Fix: cut the "Thoughts?" line.
2. **Reach-killer: hashtags, and Platform format (Weak)** (Ready): voice.md lists no hashtags, and the LinkedIn file says none by default. Fix: delete the line "#DataEngineering #FinOps".
3. **Reach-killer: hype claim "massively"** (Needs you): the claim is unquantified and line 3 does not qualify it. Question: how much did the warehouse bill fall, as a dollar amount or a percentage, and over which period?
4. **Substance (Weak)** (Needs you): "Most of our models turned out to be skipping most days" has no counts. Question: how many models does the change check cover, and how many of them skipped on a typical day?
5. **Proof and limits (Missing)** (Needs you): no baseline or limit is given. Question: what did the bill cost before and after the change, and did the check miss any change or cause any problem?
6. **Tension (Weak)** (Ready): the cost is implied, and the post's own words state it. Fix: after line 1, add "We were recomputing tables that had not changed." before "The trick was boring: stop recomputing tables that had not changed.", so the cost is named before the trick.
7. **Close (Weak)** (Ready): the last ask fails the close rule. Fix: end the post on "Before you buy more compute, count how many of your jobs redo yesterday's work." with no ask after it.
8. **Archetype fit (Weak)** (Needs you): A17's before-and-after skeleton needs the before and after figures. Question: what was the warehouse bill for the quarter before and after the change?

## Shareability

Someone sends this to a data platform lead because it gives a check they can run on their own jobs before they buy more compute. Ready fixes 1, 2, and 7 would leave the post with its one usable action and without the bait and hashtags, so the sharing reason is not weakened.

## Metric to watch

Reactions plus comments as a share of followers at 24 hours, the Mixed signal for A17.
