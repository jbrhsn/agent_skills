# Publishing notes: Tablestore 3.0 shipped yesterday. I ran our nightly job on it.

## At a glance

- **Archetype and game:** News + personal test, Moment: reach while the news is fresh
- **Length:** 205 words, about 1 min read
- **Topic:** Data

## Where to publish

- **First choice:** Self-publish now, because the draft is a release test and the Moment game depends on the news peg; Medium's review takes 1 day to 2 weeks
- **Fallback:** Towards Data Engineering, for a later evergreen follow-up rather than this news piece, if you want a publication
- **Fit check:** length is short for this archetype (typical 800-1,200 words), and the notes do not suggest padding it; remit and red lines checked: no price talk or hype in the piece; terms to accept: none
- **How to submit:** publish on Medium directly; no submission route
- **Guideline:** none for self-publishing. If you later submit to Towards Data Engineering, re-read its guidelines at https://medium.com/towards-data-engineering/writing-guidelines-towards-data-engineering-bac358152099 and check "Last published" is within 30 days before submitting
- **Rule of thumb:** None in the draft

## Paywall

- **Decision:** Paywall it, because only paying members' reads earn, and the default for a Moment piece is member-only
- **Friend link:** Share it off Medium (LinkedIn, newsletter, direct messages), or at most once at the end of the story; never at the top

## Story settings

- **Display headline:** Tablestore 3.0 shipped yesterday. I ran our nightly job on it.
- **Subtitle:** Faster on our nightly rollup, but peak memory rose from 9 GB to 14 GB.
- **SEO title:** Tablestore 3.0 Performance Test for Nightly Jobs
- **URL slug:** tablestore-3-0-performance-test-nightly-jobs
- **SEO description:** Tablestore 3.0 cut our nightly rollup median from 214 to 96 seconds, but peak memory rose from 9 GB to 14 GB. Check memory before you upgrade.
- **Tags:** Data Engineering, Data Science, Tablestore, Parquet, Query Performance

## Visual plan

- None in the draft
- Cover: none requested; use your own image if you have one, or add one with the image-prompts step

## Before you submit

- [ ] Rewrite these paragraphs in your own words; they are mostly new wording: None, the article reuses the draft's sentences
- [ ] Disclose any AI-generated text or images as the publication requires; add alt text to every image
- [ ] Missing baselines to add or accept: None
- [ ] Profile bio states your role and years of experience (the role is from voice.md; the years are not given)

## After publishing

- Share the hook on LinkedIn with the link in the first comment
- Share the friend link off Medium, not at the top of the story
- Answer every response in the first 48 hours
- After about a week, check read ratio and external versus internal views

## Series

- Rerun the rollup on a second dataset or on writes, since the draft's limits name both as untested; this is a follow-up to the "What this does not show" section
- Measure peak memory on a 16 GB machine, the case the draft says started swapping
