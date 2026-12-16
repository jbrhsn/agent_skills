# Publishing notes: We stopped rebuilding the warehouse every night

## At a glance

- **Archetype and game:** Claim, proof, takeaway (row 12), Authority: the piece is built to earn trust in the author's judgement, with the numbers and the bug as proof
- **Length:** 267 words, about 2 min read
- **Topic:** Data

## Where to publish

- **First choice:** Towards Data Engineering, because the draft is a data engineering pipeline lesson with numbers
- **Fallback:** Data Engineer Things, if the first choice passes or does not reply by its response time (up to 2 weeks for writer approval, so apply to both now if you have fewer than 1,000 followers)
- **Fit check:** length has no stated minimum, so nothing is padded; remit and red lines checked: no AI-generated text and no excess em dashes, so keep the piece free of both; terms to accept: none stated
- **Not chosen:** Data Science Collective (second choice in the matrix) fails the length filter, since its ideal is 800-2,500 words and this article is 267
- **How to submit:** Towards Data Engineering asks for your Medium username through its Google Form at tde.arverma.dev; Data Engineer Things asks you to apply through its form, then submit drafts directly. No response time is stated for Towards Data Engineering
- **Guideline:** https://medium.com/towards-data-engineering/writing-guidelines-towards-data-engineering-bac358152099. Re-read it and check "Last published" is within 30 days before submitting. The skill cannot see that check, so you must do it
- **Rule of thumb:** if you have fewer than 1,000 followers, apply to Towards Data Engineering and Data Engineer Things in parallel. The skill does not know your follower count

## Paywall

- **Decision:** Paywall it, because only member reads earn, and member-only was the most common paywall among data winners
- **Friend link:** share it off Medium (LinkedIn, direct messages), or at most once at the end of the story; never at the top

## Story settings

- **Display headline:** We stopped rebuilding the warehouse every night
- **Subtitle:** Incremental loads cut runtime from 6 hours to 40 minutes and compute cost by 75%
- **SEO title:** Incremental Loads vs Rebuilding a Nightly Warehouse
- **URL slug:** incremental-loads-rebuilding-nightly-warehouse
- **SEO description:** Switching a nightly sales warehouse job to incremental loads cut runtime from 6 hours to 40 minutes, with the time-zone bug we hit along the way.
- **Tags:** Data Engineering, Data Warehousing, Incremental Loads, ETL, Data Pipelines

## Visual plan

- After the results list: a bar chart of nightly runtime before and after, 6 hours and 40 minutes, from the draft's own figures. Alt text: "Bar chart: nightly job runtime, 6 hours before incremental loads, 40 minutes after." Caption: say what the bars show, for example "Runtime per run, before and after incremental loads."
- Cover: the author's own image, such as a screenshot of the run timeline. No image prompts were requested.

## Before you submit

- [ ] Rewrite these paragraphs in your own words; they are mostly new wording: None in the draft. The article keeps the draft's sentences, with only the headline and subtitle written new, and small number-as-digit changes for the voice rule ("20 minutes", "5 weeks", "2 months", "week 2")
- [ ] Disclose any AI-generated text or images as the publication requires; add alt text to every image
- [ ] Missing baselines to add or accept: None
- [ ] Do not add the 90% savings figure: the draft's own note to round the savings up to 90% is not used, since the draft's numbers give 75% ($1,800 to $450)
- [ ] Profile bio states your role and years of experience

## After publishing

- Share the hook on LinkedIn with the link in the first comment
- Share the friend link off Medium, not at the top of the story
- Answer every response in the first 48 hours
- After about a week, check read ratio and external versus internal views

## Series

- The time-zone bug and the 48-hour overlap window: how a watermark load silently skipped late edits, and the fix, from the "It was not clean" section
- The bigger-cluster decision: what the $1,100 a month option would have bought, and why it was rejected, from the second paragraph
