# Virality Review

Two procedures for a finished post: **Review** rates how ready it is to spread on its platform and writes `<post stem>_virality.md` beside it, and **Improve** rewrites the post from that report. They run separately: Review never rewrites, and Improve never re-rates. A request to make an existing post more viral or shareable runs Review, then Improve, in the same turn.

The rating measures how much of what the platform research links to reach the post already has. It is not a forecast: the research behind the platform files is a small sample of what worked, and the platforms retune their ranking often. Never predict views, reactions, followers, or a chance of going viral.

Contents: Inputs · Review steps · Components · Scoring · Report layout · Improve steps · Do not · Pre-save checklist

## Inputs

- **Post:** the file the user names. Otherwise, the highest `_v` version of `linkedin_post`, `medium_article`, or `x_posts` in the draft folder; if several platforms have one, ask which. If the user pastes the post as text, save it verbatim as `<platform stem>.md` in the content home (SKILL.md, File locations), following the no-overwrite rule, and say so. Never modify the post.
- **Platform:** from the file name (`linkedin_post` is LinkedIn, `medium_article` is Medium, `x_posts` is X), else from the request; else ask.
- **Report name:** the post's file name with `_virality` before `.md`: `linkedin_post.md` gives `linkedin_post_virality.md`, and `linkedin_post_v2.md` gives `linkedin_post_v2_virality.md`. If that report exists, save `<report name>_v2.md`, then `_v3`.
- **Source draft (optional):** the file the user names, else `draft.md` in the post's folder (only the text under `## Your draft` if it has that heading). It is the fact source for fixes. With no draft, the post itself is the only fact source, and the post may come from anywhere, not only from this skill.
- **Voice:** `voice.md` in the content home. Review reads it if it exists and never creates it. Improve needs it filled, as SKILL.md step 2 sets out.
- **Audience and goal:** from the request, the draft, or a `**For:**` line. If none states them, Review infers them from the post and marks the "Built for" line "inferred"; it asks nothing.

## Review steps

1. **Read the inputs:** the post in full, and the source draft and `voice.md` if present.
2. **Load the rules.** Read `references/core-principles.md` and the platform file (`references/linkedin.md`, `references/medium.md`, or `references/x.md`) in full.
3. **Name the archetype and signal.** LinkedIn: the archetype from Step 1 of `linkedin.md` that the post follows, or comes closest to, and the signal it is built to earn; then read only that archetype's section of `references/linkedin-archetypes.md`. Medium: the archetype and game from Step 1 of `medium.md`. X: each post's job from Step 1 of `x.md`.
4. **Rate the components** in "Components", one rating each, with a quote of at most 15 words from the post as evidence, or "absent". For X, rate each post separately.
5. **List the reach-killers** in "Scoring".
6. **Write the findings.** "What works" holds each Strong component, and "What is missing" each Missing one. "Improvements" holds one numbered item per Weak or Missing component and per reach-killer, at most 8, ordered by impact: reach-killers first, then unused draft material (below), then hook, substance, and shareability, then the rest (`linkedin.md` notes that the angle and specifics moved posts many times more than formatting did).
   - **Unused draft material:** with a draft, answer three yes or no questions about the post (for X, about the set of posts, so one post never takes on another post's angle): (a) does it tell what went wrong or nearly did? (b) does it give the result as a figure? (c) does it state a limit or catch of the author's own result? Only a "no" that the draft can answer adds material: a Ready fix in the draft's words, directly after the reach-killers, merged into the item for the component it repairs, and never dropped by the limit of 8. A "yes" adds nothing, even when the draft holds more detail.
   - **Story fixes:** when Tension or Follow-through is Weak or Missing and the post or draft holds a real moment, read `references/storytelling.md` and make the fix a story move: start at the moment, cut the run-up, move the turn later. That is Ready when it only moves or cuts lines, and Needs you when the moment itself is missing ("What did you see when you opened the file?"). It belongs to the component it repairs; story has no score of its own, and a post that works without one loses nothing.
7. **Label each improvement.** **Ready** when the fix uses only words, facts, and numbers already in the post or the draft: give the new line in quotes, or say what to cut or move. **Needs you** when the fix needs a fact, number, moment, image, or link that neither holds: give one specific question instead. Never write a fix that invents what the question asks for. Write the label exactly as `(Ready)` or `(Needs you)`, with nothing else inside the brackets; say in the problem text that an item is a reach-killer or unused draft material.
8. **Score and write.** Compute the rating with "Scoring", write the report in "Report layout", and run the pre-save checklist. Fix failures.

If the request asked to make the post better ("more shareable", "more viral", "rewrite it"), do not stop or send a final message here: go to Improve step 1 now, and name the report in Improve's final message. Otherwise, final message: the report path, the rating and band, the top 3 improvements in one line each, and one line: "Ask me to rewrite the post from this review." List every Needs you question there too, so the author can answer them in the same request.

## Components

Rate each component against the rule named for its platform. Read the cell as a pointer into the file loaded at step 2; the rule there is the authority.

| # | Component | LinkedIn | Medium | X |
|---|---|---|---|---|
| 1 | Hook | Step 2 and core-principles §3 | Step 2 headline rules | Step 2, 12 words or fewer |
| 2 | Follow-through | Step 3, line 2, inside the preview | Subtitle and Step 3 opening jobs | Line 2 raises the stakes or turns (Step 2, rule 1) |
| 3 | Tension | Step 4, tension named in words | Step 3, the gap | Step 3, the turn |
| 4 | Substance | Step 5, 2 or more specifics, and the gap check's first-hand element | Every top story centred on the author's own test, data, build, or story | Step 3, one idea made specific |
| 5 | Proof and limits | Step 5, proof table, limits, disclosure | Step 4 trust devices and limits section | Step 4 proof table, no overclaiming |
| 6 | Shareability | Core-principles §7: one trigger, the forward test, "Why would someone put their name on this?" | Same | Same, plus the post's job |
| 7 | Quotable turn | Step 4, turn line | A line from the draft's meaning that the reader could repeat | Step 5, payoff closer |
| 8 | Close | Step 9, one ask matched to the signal | Step 5, ending set by the game | Step 5, at most one ask, matching the job |
| 9 | Archetype fit | The archetype section's skeleton | The archetype's shape in Step 1 | The structure from Step 3 that fits the job |
| 10 | Platform format | Steps 6-8 and the pre-save checklist | Step 4 rhythm and subheads, and the pre-save checklist | Step 6 and the pre-save checklist |

Ratings:

- **Strong:** meets the rule in full, and the quoted line could serve as an example of it.
- **Present:** meets the rule with one minor gap.
- **Weak:** attempted, but fails the rule.
- **Missing:** absent.

When the archetype or job calls for no ask or no turn line, the absence of one rates Strong. Never rate a component down for material the post's archetype does not use.

## Scoring

Points: Strong 2, Present 1.5, Weak 0.5, Missing 0. Add the 10 components (at most 20) and halve the total, rounding down to the nearest 0.5. Example: 15.5 points gives 7.5/10.

| Score | Band |
|---|---|
| 8.5-10 | Ready |
| 6.5-8 | Close |
| 4-6 | Needs work |
| Below 4 | Not ready |

Reach-killers cap the band at Needs work, whatever the score, because the platform files say these get posts demoted or cost credibility. The score itself stays as computed. A reach-killer is any of:

- A question, greeting, or banned opening as the first line (core-principles §3)
- Engagement bait: "Thoughts?", "Agree?", a keyword-comment ask, a trade for engagement, or stacked asks
- Hashtags that `voice.md` does not list (LinkedIn), any hashtag (X), or more than 5
- A hype or death claim not qualified by line 3, or scarcity or urgency the draft does not state (core-principles §10)
- A pattern from the AI list in core-principles §9 that neither the draft nor `voice.md` uses
- With a draft: a number, name, or claim in the post that the draft does not hold, or a meaning the draft does not support

For X, score each post, then give the file the mean of the post scores, rounded down to the nearest 0.5. A reach-killer in any post caps the file's band. Two posts that share a hook type or closer, or an angle when the draft supports more than one, add an improvement under "Across the set" but do not change a score.

## Report layout

Fill every line. For X, keep the header lines, then use this layout in place of the sections from Scorecard down:

```markdown
## Post 1: <angle>

**Rating:** <N>/10, <band>

### Scorecard
(table, points, and reach-killers for this post)

### What works

### What is missing

### Improvements

## Post 2: <angle>
(the same, starting with its own **Rating:** line)

## Across the set

## Shareability

## Metric to watch
```

The single-post layout:

````markdown
# Virality review: <post title or first words>

**Post:** <path relative to the project root>

**Platform:** <LinkedIn | Medium | X>

**Rating:** <N>/10, <Ready | Close | Needs work | Not ready>

**Built for:** <signal or game> (<archetype or job>)<, inferred from the post>

**What this measures:** how much of what the platform research links to reach this post already has. It is not a forecast of views.

## Scorecard

| Component | Rating | Evidence |
|---|---|---|
| Hook | <Strong | Present | Weak | Missing> | "<quote of at most 15 words>" or absent |
(one row per component, in the order of the Components table)

**Points:** <total>/20

**Reach-killers:** <each with its quote, or "None">

## What works

- **<component>:** "<quote>": <why it helps reach on this platform, in one line>

## What is missing

- **<component>:** <what is absent and what it costs on this platform, in one line>

## Improvements

1. **<component or reach-killer>** (Ready): <the problem in one line>. Fix: "<the new line, from the post's or draft's words>" or <what to cut or move>
2. **<component>** (Needs you): <the problem in one line>. Question: <one specific question>

## Shareability

<"Someone sends this to <person> because <reason>." from the post as written, or "Not yet:" and what is missing. Then one line on how the Ready fixes change that, if they do>

## Metric to watch

<LinkedIn: the line from the "Final-message items" table in linkedin.md for the signal. Medium: read ratio and external versus internal views after about a week. X: per post, the "Worked when" line from the job table in x.md>
````

## Improve steps

1. **Find the review.** Use the report the user names, else `<post stem>_virality.md` beside the post. If none exists, run Review first and write it. Read the report and the post it names in full.
2. **Check the setup.** Read `voice.md` as SKILL.md step 2 directs, and the source draft if present. Read `references/core-principles.md` and the platform file in full, and for LinkedIn the archetype section the report names. If the report has a story fix, read `references/storytelling.md` too.
3. **Ask the Needs you questions.** Ask every one in one message, then wait, unless the request already answers them or says to skip them. Ask nothing else: a fix the report does not list is not offered or applied, even when the draft supports it, and a reply such as "apply the rest" means the rest of the report. In a non-interactive run, skip them and list them in the final message. Answers are new source material: when there is a source draft, append them to it as "Adding to the draft" in `references/author-interview.md` describes.
4. **Rewrite.** Apply every Ready fix and every answered question, and nothing else. Keep every other sentence as it is (core-principles §9). A sentence a fix adds replaces the weaker one that says the same thing: afterwards no sentence, subhead, or subtitle repeats another. If a fix conflicts with a rule in the platform file, follow the rule and report the fix as skipped. One addition is always allowed: a Medium rewrite with no `### ` subtitle gets one from the draft's or article's own words. Every improvement ends up applied, skipped with a reason, or left for an unanswered question.
5. **Check.** Run `references/quality-control.md`, with the draft, the post, and the answers as the truth source. Fix failures.
6. **Save** as the next free `_v` copy of the post: `linkedin_post.md` gives `linkedin_post_v2.md`, then `_v3`. Never overwrite the post or the report. For Medium, also write the paired `medium_notes_vN.md` from the rewritten article, as SKILL.md step 9 directs.

Do not re-rate the rewrite. Final message: the new file's path, the improvements applied by number, any skipped with the reason, any question left open, and one line: "Ask for a review of the new version to rate it."

## Do not

- Predict views, reactions, followers, or a chance of going viral, or say a post "will go viral".
- Suggest anything the platform files ban to raise reach: bait, keyword asks, hashtags `voice.md` does not list, posting times, engagement groups, or hype the draft does not make.
- Suggest a fact, number, story, testimonial, deadline, or baseline the post or draft does not hold; ask for it instead.
- Rate the author's topic or expertise. Report a mismatch with `voice.md` in the final message, as SKILL.md does.
- Rewrite the post during Review, or re-rate it during Improve.

## Pre-save checklist

- [ ] The report's name follows the post's name, and the post, draft, and `voice.md` are unchanged
- [ ] Every component has one rating and a quote of at most 15 words, or "absent"
- [ ] Points and rating follow "Scoring" exactly; the band follows the score, capped at Needs work by any reach-killer
- [ ] Every Weak or Missing component and every reach-killer has an improvement, up to 8, reach-killers first
- [ ] With a draft, each "no" to the three unused-material questions that the draft can answer has a Ready fix, right after the reach-killers, and each "yes" adds none
- [ ] Every Ready fix uses only the post's or draft's words, facts, and numbers; every fix needing anything else is Needs you, with a question
- [ ] No forecast of reach, and no suggestion the platform files ban
- [ ] For X, every post has its own rating and scorecard, and the file's rating is their mean, rounded down to the nearest 0.5
