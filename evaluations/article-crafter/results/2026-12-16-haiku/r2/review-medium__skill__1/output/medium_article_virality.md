# Virality review: Is your nightly pipeline too slow?

**Post:** medium_article.md

**Platform:** Medium

**Rating:** 3/10, Not ready

**Built for:** Authority (Claim, proof, takeaway)

**What this measures:** how much of what the platform research links to reach this post already has. It is not a forecast of views.

## Scorecard

| Component | Rating | Evidence |
|---|---|---|
| Hook | Weak | "Is your nightly pipeline too slow?" |
| Follow-through | Weak | "Data pipelines are an important part of every modern company." |
| Tension | Weak | "Sometimes the numbers were late." |
| Substance | Present | "Runtime went from 6 hours to 40 minutes." |
| Proof and limits | Missing | absent |
| Shareability | Weak | "Follow me for more data tips." |
| Quotable turn | Missing | absent |
| Close | Weak | "Thanks for reading. Follow me for more data tips." |
| Archetype fit | Present | "We switched to incremental loads." |
| Platform format | Weak | "## The problem" |

**Points:** 6/20 (halved: 3/10)

**Reach-killers:**
- Question as the headline and first line: "Is your nightly pipeline too slow?"
- Engagement bait, stacked asks: "Have you tried them? Let me know your thoughts."
- Follow ask: "Follow me for more data tips."

## What works

- **Substance:** "Runtime went from 6 hours to 40 minutes.": a result with a before and after, which is what the platform rewards.
- **Archetype fit:** "We switched to incremental loads.": the change of practice is stated as the author's own action, so the article has the claim-proof-takeaway shape.

## What is missing

- **Proof and limits:** the draft's catch (a $12,000 gap from late edits and the fix) is absent, so the article has no limits section and reads as a success story.
- **Quotable turn:** no line from the draft's meaning that a reader could repeat.
- **Tension:** the cost of the obvious fix, a bigger cluster, is left out, so the problem has no stake.
- **Shareability:** nothing says who would forward this, or why it would make them look useful.

## Improvements

1. **Reach-killer, Hook, Follow-through** (Ready): the headline is a question and the first line is background, not a moment. Fix: "We stopped rebuilding the warehouse every night", and open the article on the draft's first paragraph: "For three years our nightly job rebuilt every sales table from scratch."
2. **Reach-killer, Close, Quotable turn** (Ready): the ending asks for replies and a follow, and "Thanks for reading" is banned. Fix: cut "Thanks for reading. Follow me for more data tips. Have you tried them? Let me know your thoughts." and end on the draft's line: "What I would tell other data teams: before you scale the machine, ask whether the job needs to redo work it already did. Most of ours did not."
3. **Proof and limits, unused draft material** (Ready): the draft states a catch the article omits. Fix: after the results, add: "It was not clean. In week two we found that orders edited after midnight in another time zone arrived with an older updated_at and were silently skipped. Finance caught it: a $12,000 gap in one region's daily total. We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID. That overlap costs us about 4 minutes per run and it is the best 4 minutes we spend."
4. **Tension** (Ready): the draft's costlier alternative is missing. Fix: before "The solution", add: "The obvious fix was a bigger cluster. We priced it: another $1,100 a month, and it would have bought us maybe a year."
5. **Substance** (Ready): the draft's other specifics are cut. Fix: in the solution section, add "Three of us did it in five weeks." and "Compute cost dropped from $1,800 to $450 a month, a 75% cut." and "The job now runs every hour instead of once a night."
6. **Platform format** (Ready): the subheads "The problem", "The solution", and "Conclusion" are bare labels. Fix: "## Rebuilding every table each night had become slow" and "## We switched to incremental loads"; drop "Conclusion" and end on the line in item 2.
7. **Shareability** (Needs you): the post names no reader who would forward it. Question: Which colleague or team would you send this to, and what would they do with it?

## Shareability

Not yet: the post does not give a named reader a reason to forward it. The Ready fixes add the draft's catch and the cost of the bigger cluster, which give another data team a reason to send it on before it scales a job. The answer to the question above would name that reader.

## Metric to watch

Read ratio and external versus internal views after about a week.
