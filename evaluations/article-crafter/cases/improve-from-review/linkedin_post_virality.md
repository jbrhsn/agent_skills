# Virality review: Have you ever thought about whether your data pipeline

**Post:** linkedin_post.md

**Platform:** LinkedIn

**Rating:** 2.5/10, Not ready

**Built for:** Mixed (A17 Problem, solution, proof, reframe), inferred from the post

**What this measures:** how much of what the platform research links to reach this post already has. It is not a forecast of views.

## Scorecard

| Component | Rating | Evidence |
|---|---|---|
| Hook | Missing | "Have you ever thought about whether your data pipeline is doing too much work?" |
| Follow-through | Weak | "the results were great" |
| Tension | Missing | absent |
| Substance | Present | "Runtime went from 6 hours to 40 minutes" |
| Proof and limits | Weak | "costs went down a lot" |
| Shareability | Weak | "It was a great learning experience for the whole team." |
| Quotable turn | Missing | absent |
| Close | Missing | "Thoughts?" |
| Archetype fit | Weak | "we switched to incremental loads" |
| Platform format | Present | "#DataEngineering #ETL #BigData" |

**Points:** 5/20

**Reach-killers:** a question opener ("Have you ever thought about..."), bait ("Thoughts?"), hashtags that voice.md does not list ("#DataEngineering #ETL #BigData")

## What works

- None rated Strong. The runtime result is the closest: "6 hours to 40 minutes" is a specific, checkable number.

## What is missing

- **Hook:** the first line is a question, which the platform file bans and which earns the weakest reach in the measured samples.
- **Tension:** the late 8 a.m. numbers that forced the change are not in the post, so nothing is at stake.
- **Quotable turn:** no line states the lesson, so there is nothing for a reader to repeat when sharing.
- **Close:** "Thoughts?" is bait, and LinkedIn demotes comment bait.

## Improvements

1. **Question opener** (Ready): the first line is a question. Fix: "Our nightly job took 6 hours and finished 20 minutes before finance opened their dashboards."
2. **Bait** (Ready): "Thoughts?" asks for nothing a reader can answer. Fix: cut it and end on the turn line from item 6.
3. **Hashtags** (Ready): voice.md lists none. Fix: delete all three.
4. **Tension** (Ready): no stakes are named. Fix: "Twice in one month, the 8 a.m. revenue numbers were yesterday's."
5. **Proof and limits** (Ready): the cost result is vague and the bug is missing. Fix: "Compute cost fell from $1,800 to $450 a month, a 75% cut." Then: "Orders edited after midnight in another time zone were silently skipped, and finance found a $12,000 gap."
6. **Quotable turn** (Ready): no lesson line. Fix: "Before you scale the machine, ask whether the job needs to redo work it already did."
7. **Follow-through** (Ready): "the results were great" says nothing. Fix: cut that sentence and the "great learning experience" line.
8. **Platform format** (Needs you): a saveable image would lift the post, and the draft names none. Question: do you have the run-time chart from your dashboard to attach?

## Shareability

Not yet: nothing in the post makes a reader look useful for sending it. With fixes 4-6, a data engineer could send it to their lead before a cluster upgrade, because it shows the cheaper fix and its one catch.

## Metric to watch

Reactions plus comments as a share of followers at 24 hours; in the small-account sample, 5% was good and 15% a breakout.
