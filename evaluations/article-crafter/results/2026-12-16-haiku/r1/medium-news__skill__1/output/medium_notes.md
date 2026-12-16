# Publishing notes: Tablestore 3.0 Cut Our Nightly Rollup by More Than Half, and Raised Peak Memory

## At a glance

- **Archetype and game:** News + personal test, Moment: the piece is built to reach readers while the release is fresh, and to give one next step
- **Length:** 204 words, about 1 min read
- **Topic:** Data

## Where to publish

- **First choice:** Self-publish now, because the article is a time-sensitive reaction to a release (Moment game), and publication review takes 1 day to 2 weeks
- **Fallback:** Self-publish, since no publication is listed for the Moment game. Name a publication only for a later, evergreen follow-up
- **Fit check:** length does not meet a publication floor because none applies to self-publishing; remit and red lines checked: none apply; terms to accept: none
- **How to submit:** Medium's own story editor, published directly
- **Guideline:** not applicable for self-publishing
- **Rule of thumb:** None in the draft

## Paywall

- **Decision:** Paywall it, because only paying members' reads earn, and the topic is Data, where most winners were member-only
- **Friend link:** share it off Medium (LinkedIn, newsletter, direct messages), or at most once at the end of the story. Never at the top

## Story settings

- **Display headline:** Tablestore 3.0 Cut Our Nightly Rollup by More Than Half, and Raised Peak Memory
- **Subtitle:** The speedup was real, but on a 16 GB machine the job started swapping.
- **SEO title:** Tablestore 3.0 Rollup Speed and Peak Memory Test
- **URL slug:** tablestore-3-0-rollup-speed-peak-memory-test
- **SEO description:** Tablestore 3.0 rollup test on 120 million rows. The median dropped from 214 to 96 seconds, but peak memory rose from 9 GB to 14 GB on our nightly job.
- **Tags:** Data Engineering, Performance, Tablestore, Parquet, Batch Processing

## Visual plan

- After the median result paragraph: a bar chart of the median runtime, 2.9 at 214 seconds and 3.0 at 96 seconds, with alt text naming both values and a caption that says the median of 5 runs each
- Cover: the author's own image, or a plain chart of peak memory, 9 GB against 14 GB, against the 16 GB machine limit; no AI image of people or events

## Before you submit

- [ ] Rewrite these paragraphs in your own words; they are mostly new wording: "Subtitle" (The speedup was real...), "Headline" (Cut Our Nightly Rollup...), and the closing line starting "If you are deciding whether to upgrade..."
- [ ] Disclose any AI-generated text or images as the publication requires; add alt text to every image
- [ ] Missing baselines to add or accept: None
- [ ] Profile bio states your role and years of experience

## After publishing

- Share the hook on LinkedIn with the link in the first comment
- Share the friend link off Medium, not at the top of the story
- Answer every response in the first 48 hours
- After about a week, check read ratio and external versus internal views

## Series

- Write-up of the write test: the draft says "I did not test writes"; a follow-up could run the same rollup with writes on both versions
- Same test on a 32 GB machine: the draft's runs used 32 GB, and a follow-up could show whether the memory rise matters with headroom
- A query without an early filter: the draft's gain depends on filtering to the last 7 days before the join, so a follow-up could run the same rollup without that filter
- Next series number: None in the draft
- Everyday object for an analogy explainer: not applicable, this is a news and test piece
