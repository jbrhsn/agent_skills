# Medium Playbook

Output: `medium_article.md`, publishable text only: the display headline, the subtitle, and the body. The publishing guidance goes in `medium_notes.md`, written afterwards from `references/medium-publishing.md` (SKILL.md step 9). Scope: Medium stories.

`medium_article.md` uses exactly this markup: the headline as a `# ` line, the subtitle as a `### ` line directly under it, then the body, with `##` for section subheads.

```markdown
# <headline>

### <subtitle>

<opening paragraphs>

## <subhead>

<section text>
```

Reviewed 27 November 2026, from two teardowns: the top AI and Data stories of October 2026 (10 read in full, 62 titles counted), and 28 high-performing AI, Data, and Web3 stories by authors under 5,000 followers (May to November 2026), plus Medium's Boost guidance. Both samples count claps and responses, not reads or earnings, so treat their patterns as defaults, not laws.

Contents: How Medium rewards a story · Step 1 Archetype and game · Step 2 Headline and subtitle · Step 3 Opening · Step 4 Body · Step 5 Ending and call to action · Do not · Pre-save checklist

## How Medium rewards a story (why the rules below exist)

- Only paying members' reads earn, so the job is to be worth finishing. A read counts after about 30 seconds.
- A story's earnings are adjusted by its read ratio: member reads divided by member views. A title or opening that promises more than the body delivers lowers it.
- The angle beats the topic and the follower count. In the small-account sample the median author had 551 followers; winners took a position, ran their own test, or made a study or incident readable. Neutral explainers and price talk did not win.
- Length is not the lever. Winners ran from 2 to 22 minutes (median 8.5). Short pieces won as essays; long pieces won as reference material readers keep. The weak zone is a long piece with nothing to keep.
- Essays start conversations; tutorials collect claps. Opinion and personal essays drew about 3.1 responses per 100 claps, tutorials and reference pieces about 1.8.
- Distribution is borrowed. 16 of the 28 small-account winners ran in a publication. Self-published winners were strong personal essays or incident explainers published while the news was fresh.
- Curators and publication editors screen out sensational, generic, or formulaic packaging, summaries of other sources, and text that reads as AI-written. Stories with sensational titles, subtitles, or covers are not eligible for Boost. They look for first-hand experience, lasting value, and a non-derivative angle.
- Every top story centred on the writer's own test, data, build, or story, and showed a figure or a concrete moment within the first few paragraphs.
- The same format, repeated, compounds: series authors hit again and again.

## Step 1: Pick the archetype and the game

Pick the archetype from what the draft actually contains, using the first row that fits. Say the archetype and game in `medium_notes.md`.

| # | The draft contains | Archetype | Default game | Typical length in the samples |
|---|---|---|---|---|
| 1 | A recent release or announcement that the author then tested themselves | News + personal test | Moment | 800-1,200 words |
| 2 | A dated incident (an outage, flaw, hack, or shutdown) that the draft explains, with what is known | Incident explainer | Moment | 1,200-2,500 words |
| 3 | An experiment the author designed to answer a question, with its setup and what happened, and no news peg | First-person experiment | Authority | 2,000-3,000 words |
| 4 | A technical concept taught through an everyday object or experience the draft itself uses | Everyday-analogy explainer | Saves | 3,000-6,000 words |
| 5 | Public or own data with two numbers in tension, and the author's charts or analysis | Data story | Authority | about 1,600 words |
| 6 | A step-by-step walkthrough of a tool or method the author uses | Builder's tutorial | Saves | about 3,000 words |
| 7 | A set of concepts, patterns, or skills a named role needs, each explained in the draft | Numbered reference | Saves | 1,500-5,000 words |
| 8 | Two or more terms people confuse, or a widely used default the draft shows cracking | Correction | Saves | 1,500-2,000 words |
| 9 | A contradiction many people feel, which the draft names or argues, often with practical fixes | Named paradox | Conversation | 1,500-2,500 words |
| 10 | A personal change of mind or a reflection on how a shift affects the author's work | Personal essay | Conversation | 500-3,000 words |
| 11 | A strong claim against the consensus with high stakes, backed by named events or evidence in the draft | Contrarian take | Conversation | 2,000-3,000 words |
| 12 | None of the above (a case study, a test without a news peg, a lesson from work) | Claim, proof, takeaway | Authority | 1,000-2,000 words |

- The lengths are what winners ran, not targets. Never pad toward them; write what the draft supports.
- Row 3 needs a deliberate test with a setup, such as running the same task two ways. A change the author made to their practice and its result is row 12.
- Row 4 needs the draft's own analogy. If the draft explains a concept without one, use row 6, 7, or 12, and suggest in the notes one everyday object the author could build a future version around. Never invent the analogy into this piece.
- Row 7 needs every item explained in the draft. Never add items to reach a round number.
- Row 11 is not eligible for Boost if its packaging is sensational. Use it only when the stakes and evidence are in the draft, and keep the headline factual.

The game is what the piece is built to earn. It sets the ending (Step 5), the keepable artifact, and the publication route in the notes.

| Game | Built to earn | Ending | Keepable artifact |
|---|---|---|---|
| Conversation | Responses and follows | A question the reader can answer from their own experience | Not needed |
| Saves | Claps, saves, and search traffic | Keepsake | Required: a table, checklist, framework, or code from the draft |
| Authority | Trust in the author's judgement | Reframe + honest limit, or one concrete next step | The method, test, or repo, if the draft gives it |
| Moment | Reach while the news is fresh | One concrete next step ("what to do now") | Not needed |

Use the archetype's default game, unless the agreed goal (SKILL.md step 4) asks for another: a goal to reply, discuss, or share their experience means Conversation; a goal to save, reuse, or follow steps means Saves. A piece that tries to win two games usually wins neither.

Shape of each archetype (use only the beats the draft can fill, in this order):

1. **News + personal test:** what just happened, in one line -> why it matters to the reader's daily work -> what the author tested and on what -> setup in short lines -> the result, with numbers and a baseline -> why it happened -> one catch -> limits of the test -> how to reproduce it, if the draft gives the method.
2. **Incident explainer:** the dated incident in line one -> who is affected and why it matters -> what happened, in order -> what is fact and what is speculation, kept apart -> what to do now -> what is still unknown.
3. **First-person experiment:** the question the author wanted answered -> the setup -> what happened, with the numbers or the moments -> the surprise -> where the result breaks -> what the reader can try, or what it changed for the author.
4. **Everyday-analogy explainer:** the familiar experience -> the twist that reveals the concept, named in plain words -> an open loop ("by the end you will be able to spot it yourself") -> a small honest example or dataset from the draft, threaded through every section -> a teaching ladder of plain-word subheads, one complication per section -> the opening mystery solved -> one caveat -> a keepsake.
5. **Data story:** the headline number with its source and baseline -> one line of the author's credentials from the draft -> the split or comparison that shows the pattern -> a second source that confirms it, if the draft has one -> what it might mean -> the open question.
6. **Builder's tutorial:** the gap (what existing options miss) -> where this tool or method fits -> quick start -> features or steps, one per subhead, each leading with what it does for the reader where the draft says (`core-principles.md` section 6, "So what?"), with code from the draft -> a decision guide (who should use it, when, for what) -> a keepsake.
7. **Numbered reference:** who needs this and why now -> the items, one numbered `##` subhead each, every item with what it is, when to use it, and the trade-off the draft gives -> a synthesis the draft supports: a decision table, comparison, or roadmap.
8. **Correction:** the confusion or the default, and what it costs the reader -> what each thing really is, or what the default solved -> where it breaks, with the draft's evidence -> how to tell them apart, or what to do instead -> a keepsake: the rule of thumb or comparison table.
9. **Named paradox:** the consensus -> the turn against it -> the author's verdict in a short paragraph -> personal stakes -> essay sections with claim subheads -> "How to [fix it]" with imperative subheads -> a reframe or a question to the reader.
10. **Personal essay:** the scene, confession, or change of mind -> the pushback the author got, if the draft says -> what changed -> claim subheads that read as the whole argument -> one concrete story -> light support from the draft's sources -> a question to the reader or one action.
11. **Contrarian take:** the thesis in paragraph one -> one image or metaphor from the draft that carries the argument -> the reasons, each with evidence -> the strongest objection, stated fairly, then answered -> what happens next -> return to the opening image -> what would prove the author wrong.
12. **Claim, proof, takeaway:** the claim -> the proof (number, test, build, or failure) -> how it happened -> what broke or the limit -> what to repeat.

## Step 2: Headline and subtitle

Write 5 headline options internally, then pick one. The body must pay it off. The file holds only the display headline and subtitle; the SEO title and other story settings go in `medium_notes.md`.

Headline rules:

1. A position, not a subject: a specific outcome, claim, stake, or reveal from the draft, plus one device: a number, a contrast or paradox, a counter-intuitive true fact, a correction ("Stop mixing X and Y", "X reconsidered"), an objection handler ("even if..."), a confession, or a named actor attached to a stake. A bare topic label ("An Introduction to X") never wins.
2. Never a question (`core-principles.md` section 3). In the October sample, question titles ran below the median.
3. Do not open with "I" or "My", except in archetype 3, where "I [did the unusual thing]" is the hook. Elsewhere put the author in the subtitle and the opening. "[Release] just dropped. I [test]" is fine, because the title opens on the news.
4. A number fits only when the body is a list or a teaching sequence of exactly that many parts. A listicle number on a saturated topic ("The 7 skills...") is a weak signal.
5. A product, company, or tool name alone is not a hook. Attach it to a stake, a test, or an authority the draft supplies. Money or career stakes ("a $400K/year skill") fit only when the figure or threat is in the draft.
6. Length: about 6-14 words. Put the key term early, since feeds can cut the end.
7. Banned: sensational or tabloid framing, a curiosity gap the body does not close, a claim stronger than the draft proves, "in the AI era", "matters more than ever", "everything you need to know" or "all you need to know" (unless the piece truly is complete). Several publications require the title to match the content and may rewrite it.

Headline patterns that won, by archetype (illustrations; fill them only with the draft's facts):

| Archetype | Pattern | Example from the samples |
|---|---|---|
| News + personal test | [Release] Just Dropped. I [test with a real number]. | "Polars 2.0 Just Dropped. I Threw 100 Million Rows at It." |
| Incident explainer | The [named incident or flaw]: [what the reader learns] | "The Coldcard Entropy Flaw" |
| First-person experiment | I [did the unusual thing]. [what it showed] | "I Interviewed the Same Person Twice Under Two Different Identities" |
| Everyday-analogy explainer | [Counter-intuitive true fact], And [Concept] Explains Why | "Nearly Everyone Has More Legs Than Average, And The Mode Explains Why" |
| Everyday-analogy explainer | [Concept] + [vivid object or brand] | "What Is Singular Value Decomposition? How It Helped Netflix Recommend Movies" (the question half would fail rule 2) |
| Data story | [Data point A], but [data point B in tension] | "America's at Its Richest, but Its Pride's Hit a 25-Year Low" |
| Numbered reference | [N] [things] Every [role] Should Know | "6 SQL Concepts Every Data Engineer Should Know" |
| Correction | Stop [confusing X and Y] / [Default] Reconsidered | "Stop Mixing CDM, Ontology, and Knowledge Graphs" |
| Named paradox | The [X] paradox: why [consensus value] is the one we've stopped [doing] | "The taste paradox: why the skill everyone says matters is the one we've stopped building" |
| Personal essay | [Pattern the author lived], stated as a claim | "Every new medium gets called cheating" |
| Contrarian take | [Thing] isn't [what people think] | "What AI Detectors Are Actually Detecting Isn't AI" |

Subtitle: the payoff in at most 15 words, one job, never a repeat of the headline or a hedge. Pick the job that fits the archetype:

| Job | Fits |
|---|---|
| Give away the result, with the number | News + personal test, first-person experiment, claim-proof-takeaway |
| What is known and what to do now | Incident explainer |
| What the reader will be able to do | Explainer, tutorial, numbered reference |
| The distinction or the crack, in one line | Correction |
| State the full thesis in one sentence | Paradox, personal essay, contrarian take |
| A teaser the body resolves | Data story |

## Step 3: Opening (first 150 words, by paragraph 4 at the latest)

Lines 1-2 are a concrete moment from the draft: a scene, a line the draft quotes, a surprising number, a dated news or incident line, or a confession the draft states as the author's own. Never a definition, background, or a sweeping opener; a definition, if the reader needs one, comes in paragraph 3 or later. Then four jobs, in this order:

1. The gap: the turn that sets what readers believe against what is true ("Then a teammate built it in one afternoon"). Use a gap only the draft supports.
2. Why the author: one line of proof from the draft (role, number, test, or what happened to them). If the draft has no first-hand proof, the credibility must come from evidence the draft cites, and the gap check (`core-principles.md`) already asked for a first-hand element.
3. The thesis, and who it is for and what they get.
4. For an explainer, tutorial, numbered reference, correction, or paradox: an open loop that says what the reader will be able to do by the end. The body must close it.

For Spine or Touch, plant something in the scene that the ending can return to: an object, a line, a question nobody could answer.

A reader who leaves before 30 seconds lowers the story's read ratio, so the opening must not warm up.

## Step 4: Body

Subheads:

- About one `##` subhead per 250-300 words in explainers, tutorials, references, and tests. Essays may use fewer; a piece under about 600 words may use none.
- Every subhead is a claim or a question the section answers, never a bare label. Question subheads are fine; only the headline and line 1 may not be questions.
- Pick the style by archetype: claim subheads (essays, data stories, corrections), story beats such as "The test", "The result", "One catch" (tests and experiments), numbered items (numbered references), imperatives (the how-to half of a paradox).
- Plain words beat jargon: "The chart that starts halfway up", not "Truncated y-axis".
- Skim test: the headline, subtitle, and subheads read alone must give the whole argument or method. If not, rewrite the subheads.

Running example: when the draft has one example, case, or dataset that recurs, thread it through the sections and bring it back at the end. Never split one example into several invented ones.

Section ends (Spine and most essays): a finished section is where readers leave. Where the draft has a next complication, let the last line open it ("I understood more, and I missed two action items"), and let the next subhead state it. Two or three times in a piece is plenty, and never where the draft has no turn.

Trust devices. Use every one the draft supplies; aim for at least two:

| Device | What it looks like |
|---|---|
| Show the method | How the author got the result, in one or two lines |
| State the limits | What the test or data does not show, in its own short section (below) |
| Answer the objection | The strongest objection the draft raises, stated fairly, then answered |
| Let readers rerun it | The repo, prompt, or steps, if the draft gives them |
| Triangulate | A second source that confirms the first |
| Credentials in one line | "I'm a data analyst..." from the draft, not a bio |
| Name real cases | A dated, named example from the draft |
| Credit sources | Who produced the data or chart |

Limits section: when the draft names limits, open questions, objections, or speculation, give them their own short `##` section near the end, with a plain subhead such as "What this does not show" or "Where my hypothesis broke". In an incident explainer, keep what is confirmed apart from what is speculation throughout.

Resources section: when the draft gives links, repos, datasets, papers, or named sources, end the article with a `## Resources` list of exactly those, as Markdown links where the draft gives a URL. If the draft gives none, leave the section out and never add one.

Numbers: give each key number its baseline (before/after, vs last year, vs the alternative) when the draft has one. If a key number has no baseline in the draft, keep it and flag the gap in the notes; never invent a comparison.

Rhythm and format:

- Essays, not slide decks. Half the October winners used no bullet list at all. Paragraphs of 1-4 sentences, with an occasional one-line paragraph where the draft lands a point. Do not even out paragraph lengths (core-principles section 9).
- Use bullets or a table only for parallel items the reader scans: rules, ranked options, steps, a comparison. A wall of bullets reads as filler. A numbered spine is for archetype 7 only.
- Bold: fine in tutorials for terms and UI labels, otherwise rare or none.
- Code blocks only with code the draft provides.
- Images the draft includes stay, each with a caption that says something (a meaning or the draft's own joke), not a bare "Image by author". Never add an image, link, or source the draft does not give; plan visuals in the notes instead.
- Devices such as a short verdict paragraph, "I expected X. I didn't get it.", a recurring motif, or a copy-paste payload (the exact prompt or command) are allowed only where the draft or the `voice.md` samples already use that move. At most one per section.
- Depth is the advantage here: show reasoning, a real example, and at least one counterpoint or limitation if the draft supports it.

## Step 5: Ending and call to action

Use the ending the game sets (Step 1), if the draft can support it; otherwise pick another from this table:

| Ending | What it does |
|---|---|
| Question to the reader | One question the reader can answer from their own experience, tied to the piece ("Where can't the truck go in your company?"). For the Conversation game |
| Callback | Brings back the opening scene, example, or mystery and resolves it |
| Reframe + honest limit | "X isn't [obvious cause]. It's [real cause]." then what the author cannot promise and what they can |
| Keepsake | A short checklist, table, function, or summary card of the draft's own steps that the reader keeps; for the Saves game, and never a recap of the argument |
| Hedged scenarios | "Maybe A. Maybe not." for a contrarian take, plus what would settle it |
| One concrete next step | The single action the draft recommends; "what to do now" for the Moment game |

A piece that opened on a scene should touch it again here. The callback can carry the game's ending: return to the scene, changed, then ask the question or name the step.

A `## Resources` list, when the draft supplies one, comes after the ending.

Call to action:

- None is fine: two of the ten October winners had none.
- At most one, one sentence, at the end, and only if the draft or `voice.md` supplies it (a series link, newsletter, or repo). It must match what the reader just got. Several publications allow nothing more than one sentence.
- No "Thanks for reading", no clap or follow-me ask, no affiliate or Medium membership referral link, no promise of a different topic than the piece covered.
- Never a friend link inside the article file; the skill never has that URL. Its placement goes in the notes.

## Do not

- Pad to hit a length from the archetype table or a publication's minimum.
- Add images, links, sources, analogies, datasets, list items, or examples the draft does not provide.
- Write a formula piece: a stock "X in the AI era" frame, a generic explainer with no first-hand proof, or text that reads like a summary of other sources.
- Use sensational packaging, price predictions, or rants and outrage without insight; tension needs evidence.
- Use a question headline, or one that opens with "I" outside archetype 3.
- Give a number with an invented baseline.
- Open with a definition or background.

## Pre-save checklist

- [ ] One archetype and one game are chosen, and the body follows that archetype's shape using only the draft's material
- [ ] The headline makes a claim, stake, or reveal, is not a question, opens with "I" or "My" only in archetype 3, uses no banned framing, and the body pays it off
- [ ] The subtitle states the payoff in at most 15 words
- [ ] The file starts with a `# ` headline line, then a `### ` subtitle line
- [ ] Lines 1-2 are a concrete moment, not a definition; by paragraph 4 the reader has the gap, why the author, the thesis, and what they get; any open loop is closed in the body
- [ ] The author's own test, data, build, or story is central
- [ ] Every subhead is a claim or a question, and headline, subtitle, and subheads read alone give the whole argument or method
- [ ] At least two trust devices the draft supplies, or the gap is reported in the final message; limits the draft names sit in their own short section
- [ ] The Saves game has a keepable artifact from the draft; a `## Resources` list appears only with sources the draft gives
- [ ] Bullets only for parallel items; no image, link, or source the draft does not give
- [ ] The ending matches the game or is another Step 5 type; at most one one-sentence call to action, matching the piece; no recap, no bait, no friend link
