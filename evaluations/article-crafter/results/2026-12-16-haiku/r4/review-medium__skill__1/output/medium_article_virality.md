# Virality review: Is your nightly pipeline too slow?

**Post:** medium_article.md

**Platform:** Medium

**Rating:** 2/10, Not ready

**Built for:** Authority (Claim, proof, takeaway), inferred from the post

**What this measures:** how much of what the platform research links to reach this post already has. It is not a forecast of views.

## Scorecard

| Component | Rating | Evidence |
|---|---|---|
| Hook | Weak | "Is your nightly pipeline too slow?" |
| Follow-through | Missing | absent |
| Tension | Weak | "Sometimes the numbers were late." |
| Substance | Present | "Runtime went from 6 hours to 40 minutes." |
| Proof and limits | Missing | absent |
| Shareability | Weak | "Incremental loads are a great way to speed things up." |
| Quotable turn | Missing | absent |
| Close | Weak | "Follow me for more data tips." |
| Archetype fit | Weak | "## The problem" |
| Platform format | Weak | "## Conclusion" |

**Points:** 4.5/20

**Reach-killers:** "Is your nightly pipeline too slow?" (a question as the first line); "Have you tried them? Let me know your thoughts." (engagement ask); "Follow me for more data tips." (a second ask, stacked on the first)

## What works

No component rates Strong. The closest is Substance (Present): "Runtime went from 6 hours to 40 minutes.", one figure with its before and after.

## What is missing

- **Follow-through:** there is no subtitle, so the headline's promise has no payoff line before the body starts.
- **Proof and limits:** the post gives no method and no limit. The draft's late-edit bug and its overlap window are absent, and they are the strongest proof the author has.
- **Quotable turn:** no line a reader could repeat. The draft's "Ask whether the job needs to redo work it already did" is unused.
- **Shareability:** not yet. The post has no reason to forward it to a colleague, because the bug, the catch, and the opening numbers are missing.

## Improvements

1. **Hook, reach-killer** (Ready): the headline is a question, which Medium's headline rules and the opening rule both ban. Fix: "Our nightly job went from 6 hours to 40 minutes" (the draft's own figures).
2. **Close, reach-killer** (Ready): the ending stacks replies and a follow ask. Fix: cut "Thanks for reading. Follow me for more data tips. Have you tried them? Let me know your thoughts."
3. **Proof and limits, unused draft material** (Ready): the draft tells what went wrong and the post does not. Fix: add "In week two we found that orders edited after midnight in another time zone arrived with an older updated_at and were silently skipped. Finance caught it: a $12,000 gap in one region's daily total."
4. **Proof and limits, unused draft material** (Ready): the draft states the author's catch and its cost, and the post does not. Fix: add "We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID. That overlap costs us about 4 minutes per run and it is the best 4 minutes we spend."
5. **Hook and tension** (Ready): the opening is background ("Data pipelines are an important part of every modern company"), which Step 3 bans. Fix: replace that paragraph with "For three years our nightly job rebuilt every sales table from scratch. By last March it took 6 hours and finished at 7:40 a.m., twenty minutes before the finance team opened their dashboards. Twice in one month it ran late and the 8 a.m. revenue numbers were yesterday's.", and drop "The problem" section, whose two sentences it replaces.
6. **Shareability and quotable turn** (Ready): "Incremental loads are a great way to speed things up." is generic. Fix: "Ask whether the job needs to redo work it already did. Most of ours did not."
7. **Follow-through** (Ready): the post has no subtitle. Fix: "### Incremental loads cut compute cost from $1,800 to $450 a month."
8. **Archetype fit and platform format** (Ready): the subheads are bare labels ("The problem", "The solution", "Conclusion"). Fix: rename them to "Incremental loads only process changed rows" and "Before you scale the machine", and add "The first version silently skipped late edits" over the item 3 and 4 text.

## Shareability

Not yet: the post gives a data lead no reason to forward it. Items 3 and 4 add the bug and its $12,000 cost, and item 6 adds a line a reader could repeat to a colleague.

## Metric to watch

Medium: read ratio and external versus internal views after about a week.
