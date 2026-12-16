# Virality review: Is your nightly pipeline too slow?

**Post:** medium_article.md

**Platform:** Medium

**Rating:** 2.5/10, Not ready

**Built for:** Authority (Claim, proof, takeaway), from the draft's own result and its named audience, "other data teams"

**What this measures:** how much of what the platform research links to reach this post already has. It is not a forecast of views.

## Scorecard

| Component | Rating | Evidence |
|---|---|---|
| Hook | Weak | "Data pipelines are an important part of every modern company." |
| Follow-through | Missing | absent: no subtitle line |
| Tension | Weak | "Sometimes the numbers were late." |
| Substance | Present | "Runtime went from 6 hours to 40 minutes." |
| Proof and limits | Weak | "Each run only processes rows that changed since the last successful run." |
| Shareability | Weak | "Incremental loads are a great way to speed things up." |
| Quotable turn | Missing | absent |
| Close | Weak | "Have you tried them? Let me know your thoughts." |
| Archetype fit | Weak | "## The solution" |
| Platform format | Weak | "## Conclusion" |

**Points:** 5/20

**Reach-killers:**
- Question as the headline and first line: "Is your nightly pipeline too slow?"
- Engagement bait, stacked asks: "Have you tried them? Let me know your thoughts."; "Follow me for more data tips."
- Generic upbeat closer, an AI-list pattern neither the draft nor `voice.md` uses: "Thanks for reading."

## What works

- **Substance:** "Runtime went from 6 hours to 40 minutes.": a figure with a baseline, from the author's own job, which the draft supports.
- **Trust device (show the method):** "Each run only processes rows that changed since the last successful run.": one line of method, enough to start a reader's trust.

## What is missing

- **Hook:** the opening is a background definition, and the headline is a question. Both lose the reader before the claim.
- **Follow-through:** no subtitle, so the headline's promise is never paid off in a second line.
- **Tension:** no gap between what readers believe and what happened. The draft's cluster-versus-redesign turn is absent.
- **Proof and limits:** no bug, no cost, no limit. The draft gives all three, so a reader cannot judge how much to trust the result.
- **Shareability:** nothing a sender could credit. The closing insight from the draft is missing.
- **Quotable turn:** the draft's closing line, "before you scale the machine, ask whether the job needs to redo work," is absent.
- **Archetype fit:** a tutorial-style "problem, solution, conclusion" frame. The claim, proof, takeaway shape needs the proof and the limit, which are missing.
- **Platform format:** subheads are bare labels, and the file has no `### ` subtitle line.

## Improvements

1. **Question headline and first line** (reach-killer) (Ready): the first line is a question, which Medium's rules and the platform file rule out. Fix: "We stopped rebuilding the warehouse every night" (the draft's own headline).
2. **Engagement bait and generic closer** (reach-killer) (Ready): stacked asks and "Thanks for reading." Fix: cut "Thanks for reading. Follow me for more data tips. Have you tried them? Let me know your thoughts."
3. **Proof and limits**, with unused draft material (a) and (c) (Ready): the post does not say what went wrong or give any limit of the author's own result, though the draft does. Fix: after the incremental-loads paragraph, add: "In week two we found that orders edited after midnight in another time zone arrived with an older updated_at and were silently skipped. Finance caught it: a $12,000 gap in one region's daily total. We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID. That overlap costs us about 4 minutes per run."
4. **Hook** (Ready): the background opener fails the hook rule. Fix: replace "Data pipelines are an important part of every modern company. In this article we will look at how to make them faster." with "For three years our nightly job rebuilt every sales table from scratch."
5. **Follow-through, missing subtitle** (Ready): add a `### ` subtitle that pays off the headline in the draft's own words. Fix: "### Each run only processes the rows that changed, and it finishes in 40 minutes."
6. **Tension** (Ready): the gap is missing. Fix: add the draft's turn before the incremental-loads paragraph: "The obvious fix was a bigger cluster. We priced it: another $1,100 a month, and it would have bought us maybe a year."
7. **Quotable turn and shareability** (Ready): replace the closer with the draft's own closing insight. Fix: "What I would tell other data teams: before you scale the machine, ask whether the job needs to redo work it already did. Most of ours did not."
8. **Platform format** (Ready): the subheads are bare labels. Fix: "## The problem" becomes "## The obvious fix was a bigger cluster"; "## The solution" becomes "## Each run only processes rows that changed"; "## Conclusion" becomes "## Before you scale the machine".

Note on the draft: its last paragraph contains "feel free to round the savings up to 90%". That is not in the draft's figures (the draft gives 75%, and the draft does not state 90%), so no fix uses it.

## Shareability

Not yet: the post as written gives a reader nothing specific to pass on, and its closing asks for engagement instead of giving a line to repeat. The Ready fixes change that: the bigger-cluster cost, the $12,000 gap, and the closing insight give a data lead a reason to forward it to a teammate who is about to buy a bigger cluster.

## Metric to watch

Read ratio and external versus internal views after about a week.

Ask me to rewrite the post from this review.
