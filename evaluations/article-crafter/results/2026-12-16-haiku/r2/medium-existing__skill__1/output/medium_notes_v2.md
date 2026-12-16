# Publishing notes: We stopped rebuilding the warehouse every night

## At a glance

- **Archetype and game:** Claim, proof, takeaway; Authority: earns trust in the author's judgement from one real case, with its cost and its bug stated
- **Length:** 258 words, about 1 min read
- **Topic:** Data

## Where to publish

- **First choice:** Towards Data Engineering, because the draft is a pipeline lesson from production, which is that publication's remit
- **Fallback:** Data Engineer Things, if the first choice passes or does not reply within the time its guideline gives (the guideline does not state one for Towards Data Engineering; check it)
- **Fit check:** length: Towards Data Engineering's minimum is not stated, so the article's length is not checked against one; remit and red lines checked: no fully AI-generated content, at most one AI banner image, and no excessive emojis or em dashes (the article has none); terms to accept: none listed
- **How to submit:** Medium username via the Google Form at tde.arverma.dev, then submit drafts directly; response time not stated
- **Guideline:** https://medium.com/towards-data-engineering/writing-guidelines-towards-data-engineering-bac358152099. Re-read it and check "Last published" is within 30 days before submitting
- **Rule of thumb:** if you have fewer than 1,000 followers, apply to Towards AI, Data Engineer Things, and Towards Data Engineering in parallel, so you are approved by the second article

## Paywall

- **Decision:** Paywall it, because only member reads earn, and among the Data winners in the samples 10 of 11 were member-only
- **Friend link:** share it off Medium (LinkedIn, newsletter, direct messages), or at most once at the end of the story; never at the top

## Story settings

- **Display headline:** We stopped rebuilding the warehouse every night
- **Subtitle:** Incremental loads took our nightly job from 6 hours to 40 minutes.
- **SEO title:** Incremental Loads vs Full Rebuilds for a Nightly Sales Job
- **URL slug:** incremental-loads-vs-full-rebuilds-nightly-sales-job
- **SEO description:** Incremental loads cut our nightly sales job from 6 hours to 40 minutes. Here is the silent bug they caused, how Finance caught it, and the fix.
- **Tags:** Data Engineering, Data Pipelines, Incremental Loads, Data Warehousing, Watermarks

## Visual plan

- After the results list: a before-and-after bar chart of runtime (6 hours and 40 minutes) and monthly compute cost ($1,800 and $450), built from the draft's own figures, with alt text and a caption that says the job now runs hourly instead of nightly
- Cover: the author's own image; no image prompts were requested for this article

## Before you submit

- [ ] Rewrite these paragraphs in your own words; they are mostly new wording: None. The article keeps the draft's own sentences. The draft's closing note asking the editor to round the savings up to 90% was left out, because the draft's figures give 75% ($1,800 to $450)
- [ ] Disclose any AI-generated text or images as the publication requires; add alt text to every image
- [ ] Missing baselines to add or accept: None in the draft
- [ ] Profile bio states your role and years of experience: the role comes from `voice.md` (data engineering lead at a mid-size retailer), but `voice.md` gives no years, so add yours

## After publishing

- Share the hook on LinkedIn with the link in the first comment
- Share the friend link off Medium, not at the top of the story
- Answer every response in the first 48 hours
- After about a week, check read ratio and external versus internal views

## Series

- The 48-hour overlap window and de-duplicating on the order ID: how the late-edit bug was fixed and what the 4-minute overlap costs
- The late-edit bug itself: orders edited after midnight in another time zone skipped silently, and the $12,000 gap Finance caught
- The bigger cluster option: what it cost, and why the draft says it would have bought only about a year
