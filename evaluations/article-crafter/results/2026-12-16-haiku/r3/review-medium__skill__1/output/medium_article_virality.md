# Virality review: Is your nightly pipeline too slow?

**Post:** medium_article.md

**Platform:** Medium

**Rating:** 3/10, Not ready

**Built for:** Authority (claim, proof, takeaway), inferred from the post

**What this measures:** how much of what the platform research links to reach this post already has. It is not a forecast of views.

## Scorecard

| Component | Rating | Evidence |
|---|---|---|
| Hook | Weak | "Is your nightly pipeline too slow?" |
| Follow-through | Missing | absent |
| Tension | Weak | "Sometimes the numbers were late." |
| Substance | Present | "Runtime went from 6 hours to 40 minutes." |
| Proof and limits | Missing | absent |
| Shareability | Weak | "Runtime went from 6 hours to 40 minutes." |
| Quotable turn | Weak | "Incremental loads are a great way to speed things up." |
| Close | Weak | "Have you tried them? Let me know your thoughts." |
| Archetype fit | Present | "The solution" |
| Platform format | Weak | "The problem" |

**Points:** 6/20

**Reach-killers:** "Is your nightly pipeline too slow?" (a question as the first line); "Have you tried them? Let me know your thoughts." (stacked asks, engagement bait)

## What works

- **Substance:** "Runtime went from 6 hours to 40 minutes.": a before-and-after figure from the author's own team. It sits in the body, a few paragraphs late.
- **Archetype fit:** "The solution": the claim, proof, takeaway shape is there, but the section labels do not carry it.

## What is missing

- **Follow-through:** no subtitle, and the opening is background ("Data pipelines are an important part of every modern company."), so the payoff is never promised. Readers who leave before about 30 seconds lower the read ratio.
- **Proof and limits:** no method and no stated limit, so the 6-to-40-minute result has nothing to earn trust. Top Medium stories show the method and what the result does not show.

## Improvements

1. **Hook** (reach-killer: the title is a question; Weak: the first line is background) (Ready): the title asks a question and the body opens on a definition. Fix: headline "We stopped rebuilding the warehouse every night"; open the body with "For three years our nightly job rebuilt every sales table from scratch." and drop "Data pipelines are an important part of every modern company. In this article we will look at how to make them faster."
2. **Close** (reach-killer: stacked asks and engagement bait; Weak; quotable turn Weak) (Ready): Fix: cut "Thanks for reading. Follow me for more data tips. Have you tried them? Let me know your thoughts." and end the article with "What I would tell other data teams: before you scale the machine, ask whether the job needs to redo work it already did. Most of ours did not."
3. **Tension** (unused draft material: the draft says what went wrong and the post does not) (Ready): the post never tells the bug. Fix: after the results list, add "It was not clean. In week two we found that orders edited after midnight in another time zone arrived with an older updated_at and were silently skipped. Finance caught it: a $12,000 gap in one region's daily total."
4. **Proof and limits** (unused draft material: the draft states the catch of the result and the post does not; Missing) (Ready): Fix: add "We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID. That overlap costs us about 4 minutes per run and it is the best 4 minutes we spend." after item 3.
5. **Follow-through** (Missing: no subtitle) (Ready): add the subtitle "Ask whether the job needs to redo work it already did." under the headline.
6. **Shareability** (Weak) (Needs you): nothing in the post gives a reader a reason to forward it to a colleague. Question: Who is the one colleague you would forward this to, and what would they do with it?
7. **Platform format** (Weak): the subheads are bare labels. Fix: rename "## The problem" to "## The nightly job rebuilt every sales table from scratch", rename "## The solution" to "## Instead we switched to incremental loads", and remove "## Conclusion", which item 2 replaces.

## Shareability

Not yet: nothing in the post gives a data engineer a reason to forward it. The result is there (6 hours to 40 minutes), but no line says what a team should take from it. The Ready fixes in items 1 and 2 put the draft's own takeaway at the close and the bug and its fix in the middle, which gives the sender something specific to point to.

## Metric to watch

Medium: read ratio, and external versus internal views, after about a week.
