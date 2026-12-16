# Publishing notes: We stopped rebuilding the warehouse every night

## At a glance

- **Archetype and game:** Claim, proof, takeaway (archetype 12), Authority: what the piece is built to earn is trust in the author's judgement about one pipeline change
- **Length:** 165 words of body text, about 1 min read
- **Topic:** Data

## Where to publish

- **First choice:** Towards Data Engineering, because the article is a data engineering lesson from the author's own pipeline work
- **Fallback:** Data Engineer Things, if Towards Data Engineering does not reply or passes; if neither accepts, self-publish
- **Fit check:** length has no stated minimum at either venue, so nothing needs padding; remit and red lines checked: no fully AI-generated text, no excessive emojis or em dashes at Towards Data Engineering, and no marketing at Data Engineer Things; terms to accept: none
- **How to submit:** Towards Data Engineering: Medium username through its Google Form, with response time not stated. Data Engineer Things: apply through its form, then submit drafts directly, with up to 2 weeks for writer approval
- **Guideline:** [Towards Data Engineering writing guidelines](https://medium.com/towards-data-engineering/writing-guidelines-towards-data-engineering-bac358152099) and [Data Engineer Things](https://blog.dataengineerthings.org/write-for-data-engineer-things-32dc9294c5db). Re-read both and check "Last published" is within 30 days before submitting
- **Rule of thumb:** if you have fewer than 1,000 followers, apply to Towards Data Engineering and Data Engineer Things in parallel, so you are approved by the second article

## Paywall

- **Decision:** Paywall it, because the topic is Data, where most winners were member-only, and the game is Authority, which earns from member reads
- **Friend link:** share it off Medium (LinkedIn, direct messages), or at most once at the end of the story; never at the top

## Story settings

- **Display headline:** We stopped rebuilding the warehouse every night
- **Subtitle:** Incremental loads, and the orders they silently skipped
- **SEO title:** Incremental Loads for a Nightly Data Pipeline, Explained
- **URL slug:** incremental-loads-nightly-data-pipeline
- **SEO description:** Switching a nightly sales pipeline from full rebuilds to incremental loads cut runtime from 6 hours to 40 minutes, with one silent data gap to watch for.
- **Tags:** Data Engineering, Data Pipelines, Incremental Loads, Data Warehouse, ETL

## Visual plan

- After the paragraph ending "Runtime went from 6 hours to 40 minutes.": a bar chart of the runtime before and after, 6 hours against 40 minutes, from the draft's own figures; alt text: "Bar chart: nightly job runtime, 6 hours before incremental loads, 40 minutes after"; caption that states the baseline
- Cover: the author's own image, or a plain illustration from image_prompts.md if one is requested later; no photoreal AI image of people or events

## Before you submit

- [ ] Rewrite these paragraphs in your own words; they are mostly new wording: None; every new sentence is the draft's own
- [ ] Disclose any AI-generated text or images as the publication requires; add alt text to every image
- [ ] Missing baselines to add or accept: None in the draft
- [ ] Profile bio states your role and years of experience

## After publishing

- Share the hook on LinkedIn with the link in the first comment
- Share the friend link off Medium, not at the top of the story
- Answer every response in the first 48 hours
- After about a week, check read ratio and external versus internal views

## Series

- Why the 48-hour overlap window: the draft's fix for the time-zone gap, and what it costs per run
- Pricing a bigger cluster before a rewrite: the $1,100 a month option the draft says would have bought about a year
- The updated_at watermark and the orders it skipped: how the watermark was chosen and what the draft says about tracking changed rows
