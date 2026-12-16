# Publishing notes: We stopped rebuilding the warehouse every night

## At a glance

- **Archetype and game:** Claim, proof, takeaway (archetype 12), Authority: trust in the author's judgement, earned by the figures and the one catch the draft gives
- **Length:** about 240 words, about 1 min read
- **Topic:** Data

## Where to publish

- **First choice:** Towards Data Engineering, because it takes practical data engineering and pipeline lessons
- **Fallback:** Data Engineer Things, if the first choice passes or does not reply by its response time
- **Fit check:** length: the article is short and does not meet the 1,000-2,000 words this archetype usually runs; the publication states no minimum, so do not pad to reach one; remit and red lines checked: fully AI-generated content and excessive emojis or em dashes; terms to accept: none
- **How to submit:** Medium username via the Google Form at tde.arverma.dev, then the publication's response time (not stated)
- **Guideline:** https://medium.com/towards-data-engineering/writing-guidelines-towards-data-engineering-bac358152099. Re-read it and check "Last published" is within 30 days before submitting
- **Rule of thumb:** if you have fewer than 1,000 followers, apply to Towards Data Engineering and Data Engineer Things in parallel so you are approved by the second article

## Paywall

- **Decision:** Paywall it, because only member reads earn and this is a Data piece, where most winners were member-only
- **Friend link:** share it off Medium (LinkedIn, direct messages), or at most once at the end of the story; never at the top

## Story settings

- **Display headline:** We stopped rebuilding the warehouse every night
- **Subtitle:** Ask whether the job needs to redo work it already did.
- **SEO title:** Incremental Loads for a Slow Nightly Data Pipeline
- **URL slug:** incremental-loads-slow-nightly-data-pipeline
- **SEO description:** How we cut a nightly sales pipeline from 6 hours to 40 minutes with incremental loads, and the time-zone bug that skipped orders along the way.
- **Tags:** Data Engineering, Data Pipelines, Incremental Loads, Watermarks, Data Warehouse

## Visual plan

- After "Instead we switched to incremental loads": a bar chart of runtime (6 hours vs 40 minutes) and monthly compute cost ($1,800 vs $450), from the draft's figures; alt text and a caption that says what the bars show
- Cover: the author's own image; no AI image was requested

## Before you submit

- [ ] Rewrite these paragraphs in your own words; they are mostly new wording: None in the draft (all text is the draft's own sentences)
- [ ] Disclose any AI-generated text or images as the publication requires; add alt text to every image
- [ ] Missing baselines to add or accept: None
- [ ] Publication-specific check: none stated by the guideline for length or structure
- [ ] Profile bio states your role and years of experience

## After publishing

- Share the hook on LinkedIn with the link in the first comment
- Share the friend link off Medium, not at the top of the story
- Answer every response in the first 48 hours
- After about a week, check read ratio and external versus internal views

## Series

- The week-two bug: orders edited after midnight in another time zone, skipped by the old watermark, with the $12,000 gap (from the draft)
- The overlap window: re-reading 48 hours on every run and de-duplicating on the order ID, and its cost of about 4 minutes per run (from the draft)
