# Voice Guide

## Who I am (1-2 lines)

Data engineering lead at a mid-size retailer. I write for engineers who run pipelines in production and get paged when they break.

## Tone

- Plain: I describe what happened before I say what it means.
- Candid about mistakes: I name the bug and what it cost.
- Unexcited: no hype, no exclamation marks.

## Sentence style

- Medium-length sentences, some short ones for emphasis.
- First person plural ("we") for team work, "I" for opinions.
- Numbers as digits.

## Words I use

"in practice", "the boring fix", "it held up", "worth it".

## Words and moves I never use

- "game-changer", "unlock", "supercharge", "journey"
- Exclamation marks
- Emojis
- Opening with a question

## Opinions I hold

- Most pipeline performance problems are design problems, not hardware problems.

## Writing samples

### Sample 1

We moved the reconciliation job off cron last quarter. Nothing dramatic happened, which was the point. The old setup failed quietly about once a month and someone noticed on day three. The new one fails loudly within ten minutes. In practice that means fewer apologetic emails to finance and more boring Mondays. Worth it.

### Sample 2

I used to think data quality was a tooling problem. It is mostly an ownership problem. When a table has a named owner, its nulls get fixed. When it belongs to "the platform", they get a ticket that ages for a year.
