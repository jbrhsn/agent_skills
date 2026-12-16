# Virality review: Is your nightly pipeline too slow?

**Post:** medium_article.md

**Platform:** Medium

**Rating:** 2.5/10, Not ready

**Built for:** Trust in the author's judgement (Authority game; archetype 12, Claim, proof, takeaway)

**What this measures:** how much of what the platform research links to reach this post already has. It is not a forecast of views.

## Scorecard

| Component | Rating | Evidence |
|---|---|---|
| Hook | Weak | "Is your nightly pipeline too slow?" |
| Follow-through | Missing | absent |
| Tension | Weak | "Sometimes the numbers were late." |
| Substance | Present | "Runtime went from 6 hours to 40 minutes." |
| Proof and limits | Weak | "Each run only processes rows that changed since the last successful run." |
| Shareability | Missing | absent |
| Quotable turn | Weak | "Incremental loads are a great way to speed things up." |
| Close | Weak | "Have you tried them? Let me know your thoughts." |
| Archetype fit | Weak | "We switched to incremental loads." |
| Platform format | Weak | "## The problem" |

**Points:** 5.0/20

**Reach-killers:**
- A question as the first line: "Is your nightly pipeline too slow?"
- Engagement bait and stacked asks: "Have you tried them? Let me know your thoughts." with "Follow me for more data tips." before it
- A signposting pattern that neither the draft nor `voice.md` uses: "In this article we will look at how to make them faster."

## What works

- None rated Strong. The runtime figure is the strongest line: "Runtime went from 6 hours to 40 minutes." (Substance, Present) gives the reader a number with a baseline.

## What is missing

- **Follow-through:** no subtitle, so the promise of the piece is not stated under the headline, and the opening does not give the gap, the author's proof, or the thesis. Medium readers who leave before 30 seconds lower the story's read ratio.
- **Shareability:** no line tells a reader whom to send this to or why. The only takeaway is generic.
- **Proof and limits:** the post shows one method and no limit or catch. The draft's catch (a silently skipped time-zone edge case, and a $12,000 gap caught by finance) is left out, so the piece reads as a clean win.

## Improvements

1. **Hook** (reach-killer: question headline; background opener and signposting) (Ready): The headline is a question, and the first two sentences are background. Fix: headline "We stopped rebuilding the warehouse every night" (the draft's own title). Open on "Our nightly job rebuilt every sales table from scratch and it had become slow." and cut "Data pipelines are an important part of every modern company. In this article we will look at how to make them faster."
2. **Close** (reach-killer: engagement bait and stacked asks) (Ready): Cut "Thanks for reading. Follow me for more data tips. Have you tried them? Let me know your thoughts."
3. **Proof and limits** (unused draft material, question c answered no) (Ready): The post states no limit or catch, and the draft does. Fix: add after the runtime paragraph the draft's paragraph that begins "It was not clean. In week two we found that orders edited after midnight in another time zone arrived with an older updated_at and were silently skipped."
4. **Tension** (unused draft material, question a answered no) (Ready): The draft says what went wrong and the post does not. Fix: replace "Sometimes the numbers were late." with "Twice in one month it ran late and the 8 a.m. revenue numbers were yesterday's."
5. **Follow-through** (Missing: no subtitle) (Ready): Fix: add the subtitle "### Incremental loads, and the orders they silently skipped", which states the catch the body then pays off.
6. **Quotable turn and shareability** (Weak and Missing, one fix for both) (Ready): The closing line is generic, and nothing in the post is worth forwarding. Fix: replace "Incremental loads are a great way to speed things up." with "Before you scale the machine, ask whether the job needs to redo work it already did. Most of ours did not."
7. **Archetype fit and platform format** (Weak) (Ready): The subheads are labels, and the post has no claim line. Fix: drop "## The problem", rename "## The solution" to "## We switched to incremental loads", and rename "## Conclusion" to "## Check for work the job already did".

## Shareability

Not yet: no line in the post gives a data lead a reason to send it to a teammate. After the Ready fixes, the closing line "Before you scale the machine, ask whether the job needs to redo work it already did." gives one practical point a teammate can act on.

## Metric to watch

Read ratio and external versus internal views after about a week.
