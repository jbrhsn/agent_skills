# Publishing notes: The bridge upgrade that left the door open

## At a glance

- **Archetype and game:** Incident explainer, Moment: a dated incident explained with what is known and what is not, built to earn reach while the news is fresh
- **Length:** 244 words, about 1 min read
- **Topic:** Web3

## Where to publish

- **First choice:** Self-publish now, because the matrix sends an incident piece with the Moment game to self-publishing; review takes 1 day to 2 weeks and the news peg is the lever. The incident is dated 3 November 2026, about six weeks before this draft's date, so the news peg is already older; publish soon.
- **Fallback:** Level Up Coding, as a later evergreen follow-up rather than for this incident, because it is the matrix's second choice for a smart-contract developer write-up and lists blockchain development
- **Fit check:** length has no minimum at Level Up Coding and self-publishing, so no padding is needed; remit and red lines checked: keep the piece to the incident and avoid price talk, no Medium membership referral links; terms to accept: no removal after publishing at Level Up Coding
- **How to submit:** self-publish directly on Medium; for the fallback, email <email> with a draft link, then allow up to 1 week
- **Guideline:** https://levelup.gitconnected.com/how-to-get-published-on-gitconnected-dac547ef556b. Re-read it and check "Last published" is within 30 days before submitting

## Paywall

- **Decision:** Paywall it, because only member reads earn and the free exception applies only to Conversation pieces on AI
- **Friend link:** share it off Medium (a LinkedIn post, direct messages to developers on your team), or at most once at the end of the story; never at the top

## Story settings

- **Display headline:** The bridge upgrade that left the door open
- **Subtitle:** An upgrade without initialize let an attacker drain the fee vault.
- **SEO title:** Smart Contract Upgrade Exploit Explained
- **URL slug:** smart-contract-upgrade-exploit-explained
- **SEO description:** A bridge upgrade shipped without its initialize call let an attacker take the fee vault in 17 minutes. Here is what to check in your deploy script.
- **Tags:** Blockchain, Smart Contracts, Smart Contract Security, Upgradeable Contracts, Deployment
- **Kicker:** INCIDENT

## Visual plan

- After the paragraph that starts "What is confirmed", a simple timeline from the draft's record: the upgrade at 14:02, the unguarded initialize at 14:19. Alt text: "Timeline of the bridge upgrade at 14:02 and the initialize call at 14:19." Caption: "Seventeen minutes between the upgrade and the drain."
- Cover: the author's own image, or a stylised illustration; no image prompts were requested, so none are written. Never a photoreal AI image of people or events.

## Before you submit

- [ ] Rewrite these paragraphs in your own words; they are mostly new wording: "An upgrade without initialize" (subtitle), "Same transaction does not make" (subhead), "Check your last upgrade script" (subhead)
- [ ] Disclose any AI-generated text or images as the publication requires; the article has none; add alt text to any image you add
- [ ] Missing baselines to add or accept: 410,000 dollars and 17 minutes have no baseline in the draft, such as the fee vault's balance before the loss
- [ ] Decide whether the first paragraph's parenthetical stays in the published text: it calls the bridge name "a made-up name" and says the project asked not to be named. The article keeps it as the draft wrote it
- [ ] Profile bio states your role and years of experience (role from `voice.md`: smart-contract developer who reviews deployment code; years not given)

## After publishing

- Share the hook on LinkedIn with the link in the first comment
- Share the friend link off Medium, not at the top of the story
- Answer every response in the first 48 hours
- After about a week, check read ratio and external versus internal views

## Series

- Follow-up: why CI fails any upgrade script that calls upgradeTo on its own, from the draft's last paragraph about the team's fix
- Follow-up: what a bad initialize function would still do, the limit the draft names
