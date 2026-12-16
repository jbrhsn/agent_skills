# Virality review: Is your nightly pipeline too slow?

**Post:** medium_article.md

**Platform:** Medium

**Rating:** 3/10, Not ready

**Built for:** Authority (claim, proof, takeaway), with the draft's goal for data teams to check whether a job redoes work it already did

**What this measures:** how much of what the platform research links to reach this post already has. It is not a forecast of views.

## Scorecard

| Component | Rating | Evidence |
|---|---|---|
| Hook | Weak | "Is your nightly pipeline too slow?" |
| Follow-through | Weak | "In this article we will look at how to make them faster." |
| Tension | Weak | "Our nightly job rebuilt every sales table from scratch and it had become slow." |
| Substance | Present | "Runtime went from 6 hours to 40 minutes." |
| Proof and limits | Weak | "Each run only processes rows that changed since the last successful run." |
| Shareability | Weak | "Incremental loads are a great way to speed things up." |
| Quotable turn | Missing | absent |
| Close | Weak | "Thanks for reading. Follow me for more data tips." |
| Archetype fit | Present | "## The solution" |
| Platform format | Weak | "## The problem" (no subtitle line; bare label subheads) |

**Points:** 6.5/20

**Reach-killers:**
- A question as the first line: "Is your nightly pipeline too slow?"
- Engagement bait: "Have you tried them? Let me know your thoughts." and "Follow me for more data tips."

## What works

- **Substance:** "Runtime went from 6 hours to 40 minutes.": a first-hand figure from the team's own job, in the second section.
- **Archetype fit:** "## The solution": the problem, solution, and takeaway skeleton of a claim-proof-takeaway piece is recognisable.

## What is missing

- **Quotable turn:** no line a reader could repeat; the closing line is a generic statement.
- **Proof and limits:** the post shows one method line and no bug, catch, or limit, although the draft has both.
- **Hook:** the opening is a definition and background, and the headline is a question.
- **Follow-through:** no subtitle, so the preview promises nothing.
- **Close:** a recap, a thanks, a follow ask, and a reaction ask.
- **Shareability:** no practical, social, or surprise trigger; the draft's pricing detail is absent.
- **Tension:** the conflict is named, but the post does not turn on a gap between belief and fact.
- **Platform format:** no `###` subtitle line, and the subheads are bare labels.

## Improvements

1. **Reach-killer: question as the headline** (Ready): the first line is a question, which core-principles section 3 and the Medium headline rules ban. Fix: "We stopped rebuilding the warehouse every night" (the draft's own headline).
2. **Reach-killer: engagement bait in the close** (Ready): "Have you tried them? Let me know your thoughts." and "Follow me for more data tips." ask for reactions and follows. Cut them, along with "Thanks for reading."
3. **Proof and limits, with unused draft material** (Ready): the draft says what went wrong and states the catch of the fix, and the post does neither. Add after the solution paragraph: "In week two we found that orders edited after midnight in another time zone arrived with an older updated_at and were silently skipped. Finance caught it: a $12,000 gap in one region's daily total. We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID. That overlap costs us about 4 minutes per run and it is the best 4 minutes we spend."
4. **Hook** (Ready): the first two sentences are a definition and background, which core-principles section 3 bans as an opening. Fix: start with "For three years our nightly job rebuilt every sales table from scratch." and cut "Data pipelines are an important part of every modern company. In this article we will look at how to make them faster."
5. **Shareability** (Ready): no trigger a reader would pass on. Fix: add the draft's pricing line after the tension: "We priced it: another $1,100 a month, and it would have bought us maybe a year."
6. **Tension** (Ready): the conflict is stated but not turned. Fix: "The obvious fix was a bigger cluster." before "We switched to incremental loads."
7. **Follow-through** (Ready): no subtitle. Fix: add the line "### Runtime went from 6 hours to 40 minutes after we stopped rebuilding every table".
8. **Quotable turn** (Ready): no repeatable line. Fix: replace "Incremental loads are a great way to speed things up." with "before you scale the machine, ask whether the job needs to redo work it already did."

Not listed because the limit of 8 was reached: the close's generic sentence and the platform format's bare subheads. Item 2 covers the close's asks.

## Shareability

Not yet: a data engineer has no reason to forward this, because nothing in it is a figure or a line they could repeat beyond the runtime. The Ready fixes add the $1,100 cluster comparison and the closing line, which give a teammate something to forward.

## Metric to watch

Read ratio and external versus internal views after about a week.
