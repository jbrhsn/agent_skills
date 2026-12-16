# Synthetic task: rewrite a post from its virality review

## User request

Rewrite linkedin_post.md using the suggestions in linkedin_post_virality.md.

## Scripted reply

Send this, verbatim, as the user's only reply if the executor asks the review's open question. Do not send it before.

```text
Skip that one, I don't have the chart. Apply the rest.
```

## Workspace

`linkedin_post.md` is the weak post from `review-linkedin-weak`, and `linkedin_post_virality.md` is a maintainer-written review of it with 7 Ready fixes and 1 Needs you item (the run-time chart). `draft.md` and `voice.md` are from `linkedin-normal`. Expected: `linkedin_post_v2.md` applying the Ready fixes, the post and review untouched, and no new review.
