# Publishing notes: Our nightly job went from 6 hours to 40 minutes

## At a glance

- **Archetype and game:** Claim, proof, takeaway (archetype 12), Authority: trust in the author's judgement, built on one before-and-after result and its limit
- **Length:** 198 words, about 1 min read
- **Topic:** Data

## Where to publish

- **First choice:** Towards Data Engineering, because the matrix row for a data engineering pipeline lesson names it first, and the article is a pipeline lesson
- **Fallback:** Data Engineer Things, if the first choice passes or does not reply within its stated response time (not stated for Towards Data Engineering)
- **Fit check:** length: no floor stated, so nothing to meet; remit and red lines checked: no fully AI-generated content, no more than one AI banner image, no excessive emojis or em dashes; terms to accept: none
- **How to submit:** request writer access with your Medium username through the Google Form at tde.arverma.dev, then submit the article there; response time not stated
- **Guideline:** https://medium.com/towards-data-engineering/writing-guidelines-towards-data-engineering-bac358152099. Re-read it and check "Last published" is within 30 days before submitting
- **Rule of thumb:** if you have fewer than 1,000 followers, start with publications that respond fast and need no application, and apply to Towards Data Engineering and Data Engineer Things in parallel so you are approved by the second article

## Paywall

- **Decision:** Paywall it, because only paying members' reads earn, and the Data topic has no free-reading exception
- **Friend link:** share it off Medium (LinkedIn, direct messages), or at most once at the end of the story; never at the top

## Story settings

- **Display headline:** Our nightly job went from 6 hours to 40 minutes
- **Subtitle:** Incremental loads cut compute cost from $1,800 to $450 a month.
- **SEO title:** Incremental Loads Explained for Nightly Data Pipelines
- **URL slug:** incremental-loads-nightly-data-pipelines
- **SEO description:** Incremental loads cut a nightly sales pipeline from 6 hours to 40 minutes and compute cost from $1,800 to $450 a month, and how we caught late edits.
- **Tags:** Data Engineering, Data Pipelines, Incremental Loads, Data Warehouse, Nightly Jobs

## Visual plan

- After the "Incremental loads only process changed rows" subhead: a bar chart of runtime (6 hours before, 40 minutes after) and compute cost ($1,800 before, $450 after) a month, from the draft's own figures. Alt text and caption should say what the chart shows.
- Cover: the author's own image. No AI image was requested.

## Before you submit

- [ ] Rewrite these paragraphs in your own words; they are mostly new wording: None
- [ ] Disclose any AI-generated text or images as the publication requires; add alt text to every image
- [ ] Missing baselines to add or accept: the $12,000 gap has no total in the draft to compare it with; keep it as written
- [ ] Profile bio states your role and years of experience

## After publishing

- Share the hook on LinkedIn with the link in the first comment
- Share the friend link off Medium, not at the top of the story
- Answer every response in the first 48 hours
- After about a week, check read ratio and external versus internal views

## Series

- The overlap window: how the 48-hour re-read works, and what its 4 minutes per run buys (from the draft's fix section)
- Orders edited after midnight in another time zone: how the watermark missed them and how to test for it (from the draft's bug section)
- The bigger-cluster option: what the $1,100 a month upgrade would have bought, and why the team did not take it (from the draft's first section)
