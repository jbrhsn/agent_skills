# Virality review: We cut our warehouse bill massively last quarter

**Post:** linkedin_post.md

**Platform:** LinkedIn

**Rating:** 7/10, Needs work

**Built for:** Mixed (A17, problem, solution, proof, reframe), inferred from the post. The reader is a data engineer who runs pipelines in production, per voice.md.

**What this measures:** how much of what the platform research links to reach this post already has. It is not a forecast of views.

## Scorecard

| Component | Rating | Evidence |
|---|---|---|
| Hook | Present | "We cut our warehouse bill massively last quarter without touching the cluster." (no figure) |
| Follow-through | Strong | "The trick was boring: stop recomputing tables that had not changed." |
| Tension | Present | "Before you buy more compute, count how many of your jobs redo yesterday's work." |
| Substance | Present | "We added a change check before every model run." (named specifics, no figures) |
| Proof and limits | Present | "Most of our models turned out to be skipping most days." (result with no count) |
| Shareability | Present | "Before you buy more compute, count how many of your jobs redo yesterday's work." |
| Quotable turn | Strong | "Before you buy more compute, count how many of your jobs redo yesterday's work." |
| Close | Weak | "Thoughts?" |
| Archetype fit | Present | "We added a change check before every model run." (problem, solution, result, reframe; no findings list) |
| Platform format | Weak | "#DataEngineering #FinOps" (hashtags not listed in voice.md) |

**Points:** 14/20

**Reach-killers:** "Thoughts?" (engagement bait); "#DataEngineering #FinOps" (hashtags that voice.md does not list). Both cap the band at Needs work.

## What works

- **Follow-through:** "The trick was boring: stop recomputing tables that had not changed.": it pays off the opening claim on line 2, inside the preview.
- **Quotable turn:** "Before you buy more compute, count how many of your jobs redo yesterday's work.": a line a reader can repeat, and a check they can run on their own pipelines.

## What is missing

No component is rated Missing. The two Weak ones, Close and Platform format, are covered in Improvements 1 and 2.

## Improvements

1. **Platform format** (reach-killer: hashtags) (Ready): #DataEngineering and #FinOps are not listed in voice.md, and hashtags it does not list are a reach-killer. Fix: delete the hashtag line.
2. **Close** (reach-killer: engagement bait) (Ready): "Thoughts?" asks for a reaction with no content behind it. Fix: delete it, so the post ends on "Before you buy more compute, count how many of your jobs redo yesterday's work."
3. **Hook and proof** (Needs you): "massively" gives no measure of the cut, so the opening claim has no figure. Question: How much did the warehouse bill fall, as a percentage or an amount, and over which period?
4. **Substance** (Needs you): "Most of our models turned out to be skipping most days" gives no count. Question: How many models did the change check skip, and out of how many in total?

## Shareability

Someone sends this to a FinOps or platform lead because it names a check to run before buying compute. The Ready fixes do not change that. The answers to questions 3 and 4 would give the reader a figure to forward with it.

## Metric to watch

Reactions plus comments as a share of followers at 24 hours.
