# Publishing notes: We stopped rebuilding the warehouse every night

## At a glance

- **Archetype and game:** Claim, proof, takeaway, Authority: what the piece is built to earn is trust in the author's judgement on incremental loads
- **Length:** 281 words, about 2 min read
- **Topic:** Data

## Where to publish

- **First choice:** Towards Data Engineering, because it is a data engineering how-to and pipeline lesson, the matrix row for that topic
- **Fallback:** Data Engineer Things, if the first choice passes or does not reply by its response time
- **Fit check:** length meets the floor (no floor stated); remit and red lines checked: no fully AI-generated text, no emojis, no em dashes in the article; terms to accept: none
- **How to submit:** Medium username via the Google Form at tde.arverma.dev, then submit as a draft; response time not stated
- **Guideline:** https://medium.com/towards-data-engineering/writing-guidelines-towards-data-engineering-bac358152099. Re-read it and check "Last published" is within 30 days before submitting
- **Rule of thumb:** if you have fewer than 1,000 followers, apply to Towards Data Engineering and Data Engineer Things in parallel so you are approved by the second article

## Paywall

- **Decision:** Paywall it, because only member reads earn and no publication rule overrides the default
- **Friend link:** share it off Medium (LinkedIn, newsletter, direct messages), or at most once at the end of the story; never at the top

## Story settings

- **Display headline:** We stopped rebuilding the warehouse every night
- **Subtitle:** None in the article
- **SEO title:** Incremental Loads for Slow Nightly Pipelines Explained
- **URL slug:** incremental-loads-slow-nightly-pipelines-explained
- **SEO description:** We stopped rebuilding every sales table each night. Incremental loads cut runtime from 6 hours to 40 minutes, with the late-edit catch and its fix.
- **Tags:** Data Engineering, Data Pipelines, ETL, Incremental Loads, Data Warehouse

## Visual plan

- After the subhead "We switched to incremental loads": a simple before and after bar of runtime, 6 hours against 40 minutes, from the draft's figures; alt text and a caption that says the job went from a nightly rebuild to incremental loads
- Cover: the author's own image; no image prompt was written for this post

## Before you submit

- [ ] Rewrite these paragraphs in your own words; they are mostly new wording: None (the article reuses the draft's sentences)
- [ ] Disclose any AI-generated text or images as the publication requires; add alt text to every image
- [ ] Missing baselines to add or accept: None in the draft
- [ ] Profile bio states your role and years of experience
- [ ] Add a subtitle (the article has none; a `### ` line under the headline is the expected markup)

## After publishing

- Share the hook on LinkedIn with the link in the first comment
- Share the friend link off Medium, not at the top of the story
- Answer every response in the first 48 hours
- After about a week, check read ratio and external versus internal views

## Series

- Why the updated_at watermark missed late edits, from the time-zone catch in this article
- Re-reading a 48-hour overlap window: what it costs per run and how the de-duplication on the order ID works
- The cost of a bigger cluster against an incremental job, from the figures in this article
