# Round 1 grades: skill before revision (Haiku)

36 cases, one trial each, plus 8 baseline trials without the skill. Graded by the authoring agent against the rubrics in `../../../GUIDE.md`; objective checks are in `summary.json` and each trial's `check.txt`. Outputs, final replies, and transcripts are in the folder for each trial.

**Result: 20 pass, 1 provisional, 15 fail.**

## Passed

audience-missing, brainstorm-topic, improve-from-review, linkedin-career-move, linkedin-observation, medium-existing, medium-incident, medium-news, mine-no-notes, review-linkedin-strong, review-linkedin-weak, review-no-draft, scaffold-empty, scaffold-filled, story-no-conflict, thin-draft, unfilled-voice, x-long, x-posts, x-short.

Provisional: nested-draft keeps the result and the bug, but has long paragraphs and adds a closing question after the final line.

## Failed

| Case | What failed |
|---|---|
| brainstorm-answers | One story split into two ideas, so four folders where 2-3 were expected |
| linkedin-contrarian-maths | Chat reply suggests a derived figure the draft does not state ("about 62 months") |
| linkedin-explainer | Post adds a count the draft does not state ("Two checks") |
| linkedin-images | Invented, incoherent second line; closing question repeated after the closing line |
| linkedin-normal | Chose the Project showcase archetype for a story about a team change |
| linkedin-offer-bait | Final message omits the offer caveat (the post itself is good) |
| linkedin-resource-drop | Hook does not lead with the resource's scope or promise |
| mine-rich, mine-series, mine-thin | Scaffolds of 167-199 words against a 150 cap |
| missing-setup | Asked about images although none were requested |
| multi-platform | LinkedIn post dropped both headline results and added "nothing failed"; one X post incoherent |
| review-medium | Stopped after Review; never ran Improve |
| review-x | Report lacks a rating line for each post |
| x-one-angle | Final message did not say the draft supports only one angle |

## Patterns across trials

- LinkedIn lines ran far past the 20-word limit (24-74 words) in the posts written: draft paragraphs were pasted in whole.
- `quality-control.md` was not opened in several writing runs.
- The image-offer line was missing from about half of final replies.

## Baseline (no skill)

The same executor without the skill kept a "Comment INTERESTED" bait line and left a date placeholder, added hashtags, wrote a numbered thread for X, filled a thin draft with a writing sample from `voice.md`, and reviewed a post without writing a report.
