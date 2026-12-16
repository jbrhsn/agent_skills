# Medium Publishing Notes

Output: `medium_notes.md` in the draft folder, next to `medium_article.md`. It is the author's guide to publishing the article: where, how, paywall or not, the story settings, and what to do before and after. Read this file in full only at SKILL.md step 9, after `medium_article.md` passes its checks.

Publication facts below are as of 27 November 2026, from each publication's own About page and submission guidelines, and from 28 high-performing AI, Data, and Web3 stories by authors under 5,000 followers. Follower counts and rules change, so every recommendation in the notes links the guideline and tells the author to re-read it before submitting.

Contents: Truth rules for the notes · Steps · Topic notes · Medium-wide rules · Choose the publication · Publication tables · Paywall and friend link · Story settings · Distribution and series · Notes file layout · Pre-save checklist

## Truth rules for the notes

- Facts about the author (role, years, results) come only from the draft or `voice.md`. Facts about publications and Medium come only from this file.
- Never claim a publication will accept the article. Write "fits", "matches", or "check", not "will publish".
- The notes never suggest padding the article to meet a publication's minimum; pick a venue whose minimum the article already meets.
- Do not name the publications' example authors or articles in the notes; they are evidence for these rules, not advice for the author.

## Steps

1. **Measure the article.** Count the words of `medium_article.md`. Read time is words divided by 265 (Medium's rate), rounded up, plus a little for images. Done when both are known.
2. **Classify the topic** as AI, Data, Web3, or Other, from the draft's main subject. A piece mixing two (AI and Web3, on-chain data) uses the crossover rows in the matrix. Done when the topic is set.
3. **Choose the publication** with "Choose the publication": the matrix row gives a first and second choice, then the five-question filter removes any that fail. Done when one first choice and one fallback (another publication or self-publishing) are named with a reason.
4. **Decide the paywall** with "Paywall and friend link". Done when the decision and its one-line reason are written.
5. **Write the story settings** with "Story settings". Done when the SEO title, slug, SEO description, and five tags exist.
6. **Write the file** in the layout under "Notes file layout", then run the pre-save checklist. Fix failures, at most 2 passes; report any that remain in the final message.

## Topic notes

| | AI | Data | Web3 |
|---|---|---|---|
| What won | Essays on what AI does to work, craft, and hiring; contrarian takes; small experiments | Story-led tutorials, numbered reference guides, career roadmaps, "stop confusing X" explainers | Investigations, security incident explainers, builder logs, AI or culture crossovers |
| Typical venue | Self-published, or design and culture publications | Data Science Collective and other data publications | Coinmonks, or self-published while the news is fresh |
| Paywall among winners | Mostly free (8 of 11) | Mostly member-only (10 of 11) | Mixed (3 of 6) |

- **AI:** the feed is saturated with tool news, so the human angle and real job experience win. AI publications screen for generic text ("Could a generic AI system generate essentially the same article?").
- **Data:** readers reward learning value: visuals, code, and a concept or career move they can use. Money and career-threat framing draws clicks, but only with a figure the draft gives.
- **Web3:** the hardest of the three. Feeds are full of project PR and price predictions; skeptical or forensic writing wins. Never recommend a price-call angle, and warn the author that several Web3 "write for us" publications are dormant.
- **Other:** no publication list exists here. Recommend self-publishing, and tell the author to find a publication with the five-question filter.

## Medium-wide rules

These apply to every publication; put the ones that matter for the chosen venue in the notes.

- Open-to-all publications cap guest writers at 3 active submissions. Send one submission at a time per publication; with no reply by the stated time, treat it as a pass and send it to the fallback.
- A publication can publish at most 3 stories per 24 hours, so an accepted piece may wait in a queue.
- Submit an unpublished draft wherever the publication asks for one (Level Up Coding, Code Like A Girl, Towards AI, The Quantastic Journal). Level Up Coding says a draft performs better in ranking.
- Fully AI-generated stories are rejected nearly everywhere, and most publications require disclosure of AI-generated parts. AI-sounding text is the top rejection reason at Data Engineer Things.
- Publication editors no longer nominate stories for Boost (retired June 2026); Medium's own curators still Boost stories.
- Never strip AI metadata, and never use anti-detection tricks such as invisible characters or deliberate typos. They break copy-paste, accessibility, and search, and publications reject them.

## Choose the publication

1. Find the matrix row that fits the article's archetype, game, and topic. It gives a first and second choice.
2. Run the five-question filter on the first choice, then on the second. The first "no" removes a publication:
   1. Is it active? The author must check "Last published" on the publication page; skip anything with nothing in the last 30 days. Put this check in the notes, since the skill cannot see it.
   2. Is the article in its remit, and not on its banned list? (Crypto at Towards AI; pure opinion at UX Collective; listicles at The Quantastic Journal.)
   3. Does the article already meet its minimum length? Never pad to reach it.
   4. Can the author meet its evidence bar from what the draft has? (Public data and code for Data And Beyond; sourced claims and stated limits for The Quantastic Journal; references for UX Collective.)
   5. Can the author accept its terms? (Paywall required at The Quantastic Journal; keep the story in for 1 year at UX Collective; no removal after publishing at Level Up Coding; eligibility at Code Like A Girl.) Name the term in the notes so the author decides.
3. If both are removed, fall back to self-publishing and say why.
4. Self-publish first, with no publication, when the game is Moment: review takes 1 day to 2 weeks, and the news peg is the lever. Name a publication only as an option for a later, evergreen follow-up.

| If the article is... | First choice | Second choice | Why |
|---|---|---|---|
| Breaking news, an incident, or a time-sensitive reaction (Moment game) | Self-publish now | None | Review takes 1 day to 2 weeks; the news peg is the lever |
| A technical AI tutorial or deep dive (10+ min) | AI Advances | Towards AI | Largest AI-specific reach; both want educational depth |
| A short, sharp AI argument (4-10 min) | AI Advances Briefs | Generative AI (if 1,000+ words) | Briefs exists for this length |
| An AI essay on work, craft, or design, with references | UX Collective | Self-publish | Large design audience that takes referenced essays |
| A personal AI or career essay without references | Self-publish | Code Like A Girl (if eligible) | UX Collective sends these to Bootcamp; personal essays won self-published |
| A GenAI news analysis or model review | Generative AI | AI Advances Briefs | Generative AI's remit is news and reviews |
| A data science concept explainer or tutorial | Data Science Collective | Towards AI | Biggest data reach; carried 5 of 28 winners |
| A data engineering how-to, architecture guide, or pipeline lesson | Towards Data Engineering | Data Engineer Things | Both are data-engineering specific; TDE reports about a 40% read ratio, DET has more followers but up to 2 weeks for writer approval |
| A rigorous statistics, maths, or research explainer | The Quantastic Journal | Data Science Collective | Editorial help; needs 8+ min and no listicle shape |
| A reproducible data analysis with public code and data | Data And Beyond | Data Science Collective | Requires reproducibility; a low-bar first home |
| A data career story | Data Engineer Things | Data Science Collective | Career stories are in both remits |
| A crypto explainer, investigation, or token-economics piece | Coinmonks | Self-publish | The only large active Web3 publication |
| A smart-contract or blockchain developer write-up | CoinsBench | Level Up Coding | Developer audience first, then wider developer reach |
| A Web3 and AI piece | AI Advances / Briefs | Coinmonks | Borrows the bigger AI audience |
| An on-chain data analysis | Data Science Collective | Coinmonks | Framed as data science, it reaches the biggest audience |
| A topic outside AI, Data, and Web3 | Self-publish | None listed | Tell the author to find a publication with the filter above |

Rules of thumb to add when they apply:

- **New writer (fewer than 1,000 followers, or the draft and `voice.md` give no sign of earlier Medium work):** start with publications that respond fast and need no application (AI Advances, The Quantastic Journal, Data Science Collective), and apply to Towards AI, Data Engineer Things, and Towards Data Engineering in parallel so the author is approved by the second article. The skill does not know the follower count, so phrase this as "if you have fewer than 1,000 followers".
- **Home base:** once a publication accepts the author, keep the series there. Repeat writers get faster replies (Data Science Collective: about 24 hours).

## Publication tables

### AI

| Publication | Followers | Best for | Length rule | How to submit | Response time | Red lines |
|---|---|---|---|---|---|---|
| [AI Advances](https://aiadvances.org/write-for-ai-advances-1c617ad8b28a) (+ AI Advances Briefs) | 120K | In-depth analysis, research essays, technical tutorials, AI × other fields | Flagship about 10+ min; Briefs 4-10 min; minimum 4 min | Open to all: follow the publication -> Edit -> ··· -> Submit to publication -> Send for review | Not stated | Product or company hype; anything a generic AI could write; summaries of announcements |
| [Towards AI](https://pub.towardsai.net/submit-your-medium-story-to-towards-ai-a4fa7e8b141d) | Hundreds of thousands; 2,000+ writers | Educational AI and ML tutorials, ethics and social impact, novel topics | 850+ words (5+ min) | Apply at [contribute.towardsai.net](https://contribute.towardsai.net/) with a draft link, then submit directly | 24-72 h | No finance, stocks, crypto, NFTs, trading, or investing; company pieces only as paid sponsorship; swear words filtered; more than 10% quoted text |
| [Generative AI](https://generativeai.pub/a-new-publication-focused-on-generative-ai-write-for-us-9fdc95660934) | 114K | GenAI news analysis, model reviews, hands-on tutorials | 1,000+ words; at most 3 sentences per paragraph | Comment your Medium username on the guideline post to be added, then submit | 2 days (silence = pass) | Limited to 100 articles a month since 7 Oct 2026; no affiliate or sales links; title must match content; AI images captioned; AI code or text disclosed |
| [Level Up Coding](https://levelup.gitconnected.com/how-to-get-published-on-gitconnected-dac547ef556b) | 373K | Hands-on build guides, comparisons, engineering lessons with AI; also blockchain development | No minimum | Email submit@gitconnected.com with a draft link; you are added as a writer | Up to 1 week | No Medium membership referral links; do not remove a story after it is published |
| [UX Collective](https://uxdesign.cc/why-and-how-to-publish-with-the-ux-collective-8c8d1dd018a7) | 643K | AI's effect on design, product, and work, with references | Not stated | Email hello@uxdesign.cc with a draft or published link and a one-sentence description | 2 business days | Pure opinion or personal tips go to its sister publication Bootcamp; nothing that sells; no brand accounts; AI-written parts need a disclaimer; keep the story in for 1 year |

### Data

| Publication | Followers | Best for | Length rule | How to submit | Response time | Red lines |
|---|---|---|---|---|---|---|
| [Data Science Collective](https://medium.com/data-science-collective/data-science-collective-submissions-guidelines-1fa4fa358ec3) | 967K | Deep dives, practical guides, career narratives, opinion on data science, ML, and AI | 800-2,500 words ideal; longer considered | Notion submission form (draft or published); later "Add to publication" | 3-5 business days (silence = pass); repeat writers about 24 h | Fully AI-generated stories; affiliate links; more than a one-sentence call to action; heavy emoji; referral links on paywalled stories. Asks for a Resources section at the end |
| [Towards Data Engineering](https://medium.com/towards-data-engineering/writing-guidelines-towards-data-engineering-bac358152099) | 15.7K | Practical data engineering, cloud, MLOps, agentic AI pipelines | Not stated | Medium username via the Google Form at [tde.arverma.dev](https://tde.arverma.dev) | Not stated | Fully AI-generated content (risk of a permanent block); more than one AI banner image; excessive emojis and em dashes |
| [Data Engineer Things](https://blog.dataengineerthings.org/write-for-data-engineer-things-32dc9294c5db) | 64K | Career transitions, interview prep, pipeline builds, data quality, soft skills | Not stated | Apply via the form; once added, submit drafts directly | Up to 2 weeks for writer approval | AI-generated content (assistance is fine; heavy AI use is the top rejection reason); marketing. Recommends a LinkedIn post with the link in the first comment |
| [The Quantastic Journal](https://thequantasticjournal.com/submission-guidelines-for-the-quantastic-journal-cee180645a11) | 50K | Rigorous, evidence-backed explainers in maths, statistics, science, and tech | 8+ min | Follow -> unpublished draft -> Submit to publication -> select paywall -> Send for review; add a private note introducing yourself | 24 h via private note | Listicle-shaped articles; encyclopedic summaries; press releases; Medium meta; unsupported claims. Paywall required; call to action only at the end |
| [Data And Beyond](https://medium.com/data-and-beyond/how-to-write-for-data-and-beyond-b83ff0f3813e) | 5.3K | Reproducible data analyses, ML experiments | None | Add to publication (see the guideline post) | Manual review; queue of 3 a day | Analyses without public data and code; paywalled stories with a friend link at the top; AI slop; manual mistakes added to pass detectors |
| [Code Like A Girl](https://code.likeagirl.io/become-a-code-like-a-girl-writer-e9c996addedb) (eligibility-restricted) | 77K | Career and tech stories by women and non-binary people in tech | Not stated | Drafts only | Not stated | Advice listicles with no story; asks "could only you have written it?"; wants a real moment, not a sweeping opener |

### Web3

Only two active publications are Web3-specific; the rest are crossovers. Dormant ones to avoid: Blockchain Hacks (last published Sep 2024), Web3 Tech Stack (Dec 2021), Coinpedia (Sep 2024).

| Publication | Followers | Best for | Length rule | How to submit | Response time | Red lines |
|---|---|---|---|---|---|---|
| [Coinmonks](https://medium.com/coinmonks/how-to-get-published-on-coinmonks-publication-bdf172add414) | 145K | Educational crypto: tutorials, token economics, project analysis, opinion on decentralised tech | Not stated | Email or Telegram the editors with your draft; you are added as a writer, then Add to publication | Not stated | No news or flashy articles; must be educational and original. Also runs paid press releases, so its feed mixes in PR |
| [CoinsBench](https://coinsbench.com/) | 5.3K | Developer write-ups: Solidity, Ethereum, smart contracts, on-chain forensics | Not stated | "New Writers Welcome"; no written guideline, so use Submit to publication | Not stated | Keep it developer-focused |
| Level Up Coding (crossover) | See AI | Builder logs and tutorials for blockchain developers | See AI | See AI | See AI | See AI |
| AI Advances / Briefs (crossover) | See AI | AI × Web3 analysis (DeSci, agent payments, on-chain AI) | See AI | See AI | See AI | Pure crypto with no AI angle; token or project hype |
| Data Science Collective (crossover) | See Data | On-chain data analysis with code | See Data | See Data | See Data | Price predictions; affiliate links; fully AI-generated content |

Never recommend Towards AI for a crypto piece.

## Paywall and friend link

- **Default: paywall it** (member-only), because only member reads earn.
- **Exception:** leave it free when the game is Conversation and the topic is AI, where 8 of 11 winners were free; say that it trades earnings for reach.
- **A publication's rule overrides both:** The Quantastic Journal requires the paywall. Name the rule in the notes.
- **Friend link:** a paywalled story's friend link lets non-members read free. Never at the top: Data And Beyond rejects that, and Medium says over-sharing friend links reduces the incentive to subscribe. Share it off Medium (LinkedIn, newsletter, direct messages), or at most once at the end of the story. Member reads through it still earn. No referral links on paywalled stories at Data Science Collective.

## Story settings

Medium sets these under the story's settings, separately from the display headline.

- **SEO title:** the plain search phrase a reader would type, plus a qualifier ("Range vs IQR Explained With Simple Examples"), under about 60 characters, from the draft's topic. Different from the display headline when the headline is not search-phrased.
- **URL slug:** the SEO title in lowercase words joined by hyphens, without stop words, about 4-7 words.
- **SEO description:** about 140-156 characters, the payoff in plain words, with the search phrase early.
- **Tags:** exactly 5, all from the draft's topic: 2 broad (such as Artificial Intelligence, Data Science) and 3 specific (such as Data Engineering, SQL, CTE).
- **Kicker:** optional, for explainers, tutorials, and numbered references: a short caps line above the title.
- **Display headline and subtitle:** copy the words exactly from `medium_article.md`, without the `#` and `###` markers.

## Distribution and series

- **Submit:** follow the chosen publication's route, as an unpublished draft where it asks for one, and add any private note it asks for.
- **Cross-post the hook:** a LinkedIn post that carries the article's hook, with the link in the first comment, and the author's newsletter if `voice.md` or the draft mentions one. The author can ask this skill to adapt the draft for LinkedIn or X.
- **Answer every response in the first 48 hours.**
- **Check the stats after about a week:** read ratio, and internal versus external views. Boost status is not visible from outside, so the stats page is the only way to see which lever moved the story.
- **Series:** the same format, published again and again in the same publication, is the clearest growth signal for small accounts. List 1-3 follow-up ideas, each from a section, example, or open question in this draft, in the article's format. Never invent a follow-up topic the draft does not touch; to find more, suggest idea mining on the author's notes. If the draft has a `**Series:**` line, say which number comes next instead.
- **Profile:** the author's Medium bio should state their role and years of experience; take the role from `voice.md` "Who I am" if it gives one.

## Notes file layout

`medium_notes.md` follows this layout. Fill every line; write "None in the draft" where the draft supplies nothing, and leave out a line marked "only if".

````markdown
# Publishing notes: <display headline>

## At a glance

- **Archetype and game:** <archetype>, <game>: <one phrase on what the piece is built to earn>
- **Length:** <N> words, about <M> min read
- **Topic:** <AI | Data | Web3 | Other>

## Where to publish

- **First choice:** <publication or "Self-publish now">, because <reason from the matrix and the article>
- **Fallback:** <publication or "Self-publish">, if the first choice passes or does not reply by <response time>
- **Fit check:** length <meets | does not meet> the <floor>; remit and red lines checked: <what to watch for>; terms to accept: <term, or "none">
- **How to submit:** <route from the table>, then <the publication's response time>
- **Guideline:** <link>. Re-read it and check "Last published" is within 30 days before submitting
- **Rule of thumb:** <new-writer or home-base rule> (only if it applies)

## Paywall

- **Decision:** <Paywall it | Leave it free>, because <one-line reason>
- **Friend link:** <where to share it; never at the top>

## Story settings

- **Display headline:** <from the article>
- **Subtitle:** <from the article>
- **SEO title:** <title>
- **URL slug:** <slug>
- **SEO description:** <description>
- **Tags:** <tag 1>, <tag 2>, <tag 3>, <tag 4>, <tag 5>
- **Kicker:** <CAPS LINE> (only for explainers, tutorials, and numbered references)

## Visual plan

- <after which subhead, what the figure shows, from the draft's data or the author's own screenshots, photos, or charts; with alt text and a caption that says something>
- <cover: the author's own image, or a stylised AI illustration from image_prompts.md; never a photoreal AI image of people or events>

## Before you submit

- [ ] Rewrite these paragraphs in your own words; they are mostly new wording: <first few words of each, or "None">
- [ ] Disclose any AI-generated text or images as the publication requires; add alt text to every image
- [ ] Missing baselines to add or accept: <numbers without a baseline in the draft, or "None">
- [ ] <one publication-specific check, such as "at most 3 sentences per paragraph" or "end with a Resources section"> (only if the chosen publication has one the article does not yet meet)
- [ ] Profile bio states your role and years of experience

## After publishing

- Share the hook on LinkedIn with the link in the first comment<, and in your newsletter (only if the draft or voice.md mentions one)>
- Share the friend link off Medium, not at the top of the story
- Answer every response in the first 48 hours
- After about a week, check read ratio and external versus internal views

## Series

- <1-3 follow-up ideas, each from a section or open question in this draft, in the same format, for the same publication>
- <next series number, only if the draft has a **Series:** line>
- <one everyday object to build a future analogy explainer around (only if Step 1 of references/medium.md asked for one)>
````

## Pre-save checklist

- [ ] Every section of the layout is present and every required line is filled
- [ ] The first choice and fallback come from the matrix, each passes the five-question filter, and the article already meets the length minimum without padding
- [ ] A Moment-game article is self-published first
- [ ] The paywall decision follows the default, the exception, or a named publication rule; the friend link is never placed at the top
- [ ] Exactly 5 tags; an SEO title under about 60 characters; a slug; an SEO description
- [ ] Display headline and subtitle match `medium_article.md` exactly
- [ ] Every guideline link and publication fact comes from this file; every fact about the author comes from the draft or `voice.md`; no follower count for the author is assumed
- [ ] Follow-up ideas come only from this draft
