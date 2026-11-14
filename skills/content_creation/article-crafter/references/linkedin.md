# LinkedIn Playbook

Output: `linkedin_post.md`. Publishable text only, plain text with no Markdown syntax. Scope: feed text posts, with or without an image. Articles, newsletters, carousels, and video are out of scope.

Reviewed November 2026, from a teardown of 297 posts by 17 AI and data creators (2 Oct to 1 Nov 2026) and its top 10 by reactions plus 3 x comments, plus LinkedIn's own 2026 ranking changes. Some techniques also come from two practitioner videos (November 2026); their untested ranking claims were not used. The sample is creator-led and small, so its patterns are defaults, not laws. LinkedIn's ranking rules changed twice in 2026, so prefer the substance rules below over any formatting trick.

Contents: How LinkedIn ranks · Step 1 Archetype and job · Step 2 Hook · Step 3 Line 2 · Step 4 Body · Step 5 Proof and limits · Step 6 Language and format · Step 7 Length · Step 8 Visual · Step 9 Close · Links, tags, promotion · Do not · Pre-save checklist · Final-message items

## How LinkedIn ranks (why the rules below exist)

- The feed matches a post's topic to each reader's interests and reads the author's profile as an input, so a post inside the author's stated expertise starts ahead.
- Posts with a concrete detail and a lived experience reach more than the author's average; posts with neither reach less. Substance is the biggest lever you control.
- Comment bait, recycled posts, and generic AI-sounding text are demoted. Since September 2026, classifiers limit the reach of "AI slop" (low-effort, generic, recycled posts with no point of view) and members can flag a post as slop. The target is missing substance, not AI assistance: a post with the author's own specifics and opinion is not what they look for.
- In the sample, the angle and specificity moved a post 3 to 50 times above its author's median; formatting choices moved it a few points. The two biggest breakouts came from authors with small medians, so reach is not a prerequisite.
- Where the sample showed a lift (all directional): a text post with an image broke out more often than one without; a contrarian word in line 1 ("not", "stop", "wrong", "nobody", "never") beat none, on a small count; posts of 1,500 characters or more beat posts under 300; scannable list markers helped slightly; hashtags correlated with lower breakout; a closing question alone did not lift a post; a promotional line barely hurt when the value came first; ultra-short first lines did not help, so specific beats short.
- Each kind of post earns a different signal: reference posts earn reposts, checklists earn saves and few comments, provocations earn comments, plain statements earn agreement.

## Step 1: Pick the archetype and the job

Pick the archetype from what the draft actually contains, using the first row that fits. Mixing archetypes dilutes the post. The archetype sets the body skeleton, the close, and the signal the post is built to earn. Say the archetype in the final message.

| # | The draft contains | Archetype | Built to earn | Skeleton (Step 4) | Close (Step 9) |
|---|---|---|---|---|---|
| 1 | A current news item or trend the author answers with a surprising contrast or data point | News-jack + twist | Reactions, jokes in comments | Two data points, then a short punchline | None, or the punchline |
| 2 | An opinion about the field, the platform, or the community itself, backed by the author's years in it | Community provocation | Comments | Credibility, shared annoyance, blunt verdict | A short open question |
| 3 | A repeating pattern across years or cases, with the author's position at the end | Pattern repetition | Agreement, reactions | C | None; end on the line that breaks the pattern |
| 4 | A free thing the author made or curated (series, guide, repo, list) and what is in it | Resource drop | Reactions, saves | F or a short numbered contents list | One link and a sign-off |
| 5 | A tool, feature, or resource the author used that readers likely overlooked, with how to try it | Hidden-gem reveal | Saves, reposts, comments | A, trimmed | Save line plus one specific use question |
| 6 | A list of what someone must know or do to reach a goal, grouped by area | Checklist or roadmap | Saves | E | Product line only if the draft has one |
| 7 | Three or more items, concepts, or options compared, ideally with a diagram | Explainer or reference | Reposts | B | A prediction question or the decision rule |
| 8 | A shared fear or frustration the author answers from experience, then something the reader can do | Fear, then reassurance | Reactions, identity comments | D | An identity question tied to the image |
| 9 | None of the above: a claim, the author's proof, a takeaway | Problem, solution, proof, reframe | Mixed | A, or G for a before-and-after story | One specific question, or none |

- The draft must hold the material for the archetype. A news-jack needs a news item in the draft; a resource drop needs the asset and what it contains; a hidden-gem needs how to try it and its limits. If the first matching row's material is thin, take the next row that fits.
- Row 8 and row 9 are the common cases for a lived-experience draft. Row 9 is the fallback and matches the older claim, proof, takeaway shape.
- A provocation (row 2) must follow a real argument from the draft. A bare question about the platform is a question hook, and Step 2 forbids those.
- Rows 4-6 list parts, features, or steps: apply the "So what?" test in `core-principles.md` section 6, so each item leads with what it does for the reader wherever the draft says.

## Step 2: Write the hook

The first lines decide everything. Write 5 candidates and pick the strongest. The hook makes one specific, falsifiable claim or promise. Specific nouns and numbers beat clever wording.

- Mobile cuts the post at "see more" after roughly 140-210 characters, and line breaks pull the fold earlier. The first line must sit inside that preview, stand alone, and make a specific claim: a result, a reversal, a number, or a scene from the draft.
- A full sentence that fills the preview is fine. Do not split a hook into fragments just to add line breaks.
- No question opener, no greeting, no setup, no "I'm excited to share". Core-principles section 3 wins even where a sampled post opened with a question.

Formulas that worked. Fill them only with the draft's facts:

| Formula | Pattern | Illustration | Fits archetype |
|---|---|---|---|
| Hidden gem | [Big name] shipped [useful thing]. No one noticed. | "Apple put a free LLM in your Terminal. No one noticed." | 5 |
| Everyone / nobody gap | Everyone is doing [A]. Almost nobody is doing [B]. | "Everyone is giving agents better memory. Almost nobody teaches them to forget." | 9, 5, 7 |
| Historical pattern | In [year], [thing] was dead. (repeat) then the twist | "In 1994, software was dead." | 3 |
| Money, brand, role | [Role] at [famous company] make [number]. They are tested on [specific skills]. | "Senior data engineers at Netflix can make $500k per year." | 6 |
| Effort proof | I spent [big number] [hours or attempts] on [X]. I wish I had known [specific thing]. | "I spent 1000 hours figuring out Claude the hard way." | 4, 6 |
| News-jack pivot | Everyone is talking about [news]. Meanwhile, [surprising data]. | "Everyone is talking about the IPO. Meanwhile, [revenue per employee comparison]." | 1 |
| Count + promise | [Number] [things] come up in every [topic] discussion. I drew out how each works. | "Six processors come up in every AI infrastructure discussion." | 7 |
| Rhythmic repetition | The treadmill the reader knows, then the break | "Learn Python. Learn JavaScript. Learn React..." | 8 |
| Personal update | A change or return, then the finished thing | "I have been quiet for a month. I built a free guide to dbt tests." | 4 |
| Audit count | I reviewed [N] [things]. [M] had the same [problem]. | "I audited 30 LinkedIn profiles last month. 28 had the same problem." | 9, 7 |
| Transformation | How I [got what the reader wants] without [what they will not give up]. | "How I lost weight without giving up cake." | 9, 8 |

Rules:

1. Lead with the most specific noun or number the draft gives: a tool, company, role, or figure.
2. The hook creates a gap (a surprise, a contradiction, an undelivered promise) and can be understood without context.
3. Contrarian framing is allowed only when the draft honestly backs it and acknowledges the other side. Never fake a disagreement or invent a consensus to argue with.
4. Money, brand, effort, and news hooks need the number, the name, the hours, or the news in the draft. Otherwise pick another formula.
5. Promise only what the body pays off.

Weak: "Some thoughts on AI agents and memory". Strong: "Your agent remembers everything. That's the bug." The strong one is a claim, so the body must prove it.

## Step 3: Write line 2

Line 2 earns the "see more" click. It removes the reader's objection, raises the stakes, or opens a loop. Use the one the draft supports:

| Technique | Pattern | Illustration |
|---|---|---|
| Objection killer | No [cost]. No [friction]. No [risk]. | "No account. No internet. No API bill." |
| Stakes raiser | The hard part is not [obvious]. It is [non-obvious]. | "The hard part is not building the dashboard. It is getting anyone to trust the number." |
| Twist | List the expected, then break it | "Learn SQL. Learn dbt. Learn Airflow. Then your CEO asks why the AI cannot query the warehouse." |
| Credibility | I have done [X] for [N] years, and [what changed] | The author's real role or years, from the draft |
| Open loop | And it is not [obvious cause A], [B], or [C]. | "And it's not the headline, the photo, or the banner." |

- A negation set counts as one "not X" contrast under core-principles section 9; do not stack a second contrast in the same post.
- Use an open loop only when the draft holds the real answer, and give that answer right after the fold.
- Do not pad line 2 with a technique the draft cannot fill. A plain second sentence that carries the next fact is better.

## Step 4: Pick the body skeleton

Use one skeleton, applied consistently, with only the draft's material. Beats the draft cannot fill are skipped, never invented.

| Skeleton | Beats |
|---|---|
| A. Problem, solution, proof, reframe | Name the problem with a label readers can repeat -> the solution (credit whoever built it) -> 3-5 principles or findings, each a claim plus one or two lines of why -> hard results (before and after) -> a one-sentence reframe |
| B. Catalogue with a decision rule | One short name line per item (4-7 items) -> the same three beats for each: what it is, where it is used, the trade-off -> "How I choose:" with the author's own rule |
| C. Pattern repetition | 3-4 parallel paragraphs with identical structure that change only the variable -> one line that breaks the pattern or states the position |
| D. Validate, reframe, exercise | Mirror the reader's frustration -> the author's experience-based counterpoint -> 3-4 concrete scenarios as proof -> one small exercise the reader can do today |
| E. Checklist by area | Area names as short plain lines -> 2-4 items each, all starting with the same verb pattern |
| F. Tiered resource list | Levels or stages (beginner to advanced) -> each item a short descriptive name plus the link the draft gives |
| G. Before, journey, after | Where the author started and the problem -> what they tried, including what failed -> where they ended up and what the reader can take from it |

- Name the problem or the reframe in words the reader can repeat. Do not coin a label the draft does not use.
- Parallel paragraphs in skeleton C are the one place where evenly built paragraphs are the point. Keep every other post uneven (core-principles section 9).
- The reframe is one sentence and must state something the body has not. If it only restates the post, cut it.
- Back every contrarian claim with the draft's own evidence. Tension is welcome; outrage is not.
- Make the lesson specific to a professional situation the reader recognises.

## Step 5: Add proof and state the limits

Every strong post carried at least one proof element. Use at least one, and two where the draft has them:

| Proof | Looks like |
|---|---|
| Experience | The author's years, role, or number of cases |
| Effort | Hours, attempts, or items reviewed |
| Result | A before and after, with the exact figures |
| Specifics | The exact command, flag, query, or config line |
| Scope | What the asset covers: parts, videos, hours, pages |
| Social proof | Users, readers, teams, or a testimonial, with the draft's exact count or words |

- Exact figures only, from the draft. Never round up or invent a baseline; flag a missing baseline in the final message.
- State the limits or trade-offs the draft names: what the tool cannot do, where the result may not hold. Honest limits raised trust and shares in the sample.
- The playbook's own example posts are illustrations written for it. Never reuse their figures, findings, or phrases.

## Step 6: Language and format

- One idea per line. Most lines in the strong posts ran under about 15 words, and none ran past about 20. Cut or split anything longer.
- Fragments are fine when the draft or `voice.md` uses them: "Free, private, offline, already installed."
- Numbers over adjectives: "stale claims 80 to 9", not "dramatically improved".
- Swap vague for specific: replace each "many", "several", or "various" with the items the draft names, or cut it.
- Plain words: aim for about a 5th to 7th grade reading level, with no jargon the reader would not use. Terms from the draft and `voice.md` that the reader knows stay.
- Name things: tools, companies, versions, roles. Vague text reads as generic.
- Paragraphs of 1-3 sentences with a blank line between them. A paragraph never runs past 3 lines. Avoid both a wall of text and one sentence per line on every line.
- Pick one list marker (arrow, bullet, or number) per post and use it consistently. Use lists only for parallel items. Arrow lists with a one-line explanation under each item suit skeleton A.
- Headers: no Markdown headers, no bold, no Unicode "bold" letters. In a catalogue or checklist (skeletons B and E), the item names are plain one-line labels.
- Emoji only where `voice.md` uses them: functional marks such as a save cue, zero to three per post, never as bullets or in a row.
- Core-principles section 9 applies in full: reuse the draft's sentences, add nothing, avoid the AI patterns it lists.

Before: "AI agents are revolutionising the way enterprises handle data, offering unprecedented efficiency gains!"
After: "We gave an agent read access to our warehouse. It answered 61% of analyst tickets correctly. The other 39% taught us more." The after version shows the move (numbers, a named situation, an honest limit); its figures belong to the illustration, not to your post.

## Step 7: Length

- Length follows the archetype and the draft's substance. Most strong posts ran 700-2,400 characters, and posts of 1,500 characters or more broke out more often than short ones. A typical post here is 150-400 words.
- Under about 300 characters only when the post is a single sharp contrast or joke (archetype 1) that the draft already holds as such.
- Go long only when every line is scannable and earns its place. The problem is never length; it is padding.
- Hard max 3,000 characters, counting spaces, line breaks, emojis, and hashtags. Premium does not raise this limit.
- One idea per post. Cut anything that serves a second idea.

## Step 8: Plan the visual

- A text post with a saveable image broke out more often than a text-only one, but text alone can win when the writing is itself the pattern (archetype 3).
- The image should be the artifact people save: a diagram, a screenshot of the result, a chart, a cheat sheet, or a cover graphic for a resource. Not a stock photo or a selfie.
- Match the image to the archetype: a screenshot or terminal for a hidden-gem, the author's own diagram for an explainer, a chart for a fear-then-reassurance post, a cover graphic for a resource drop, the author's own real before-and-after photo for skeleton G if they have one.
- Use only images the draft supplies or the author can make from the draft's own data. Never add an image, link, or source the draft does not give. Describe the suggestion in the final message; write detailed prompts only when the user asked for images (SKILL.md step 10).
- Put the exact words a diagram or chart needs in the final-message suggestion, so the author can build it in a diagram tool.

## Step 9: Close

Match the close to the archetype's table row, ask at most once, and ask nothing if the post is a statement people will endorse.

- A closing question alone does not lift a post. Ask only one that a reader can answer in seconds from their own experience, tied to the post's content: "Which skill on this chart took you the longest?", "What is the first file you would run through it?"
- A prediction question suits an explainer: it names a real choice the post set up.
- A sharp last line followed by one such question works well: the line leaves the thought, and the question opens the reply. It still counts as the one ask.
- A pattern or statement post ends on its last line with no question and no recap.
- Never "Thoughts?" or "Agree?", never "comment KEYWORD", and never a request to comment, like, or repost in exchange for something.
- Do not stack asks. A save line, a link, a newsletter, a book, a follow request, and a question together backfire on the content that carries them.

## Links, tags, promotion

- Include a link only when the draft provides it and the click is the goal, as in a resource drop. Links inside resource posts did not hurt in the sample. Do not write "link in comments" lines.
- No hashtags by default; they correlated with lower breakout and show no benefit. Add up to 3 relevant ones at the end only when `voice.md` says the author uses them.
- Promotion (a course, newsletter, book, or service) is allowed as one line at the end, only when the draft supplies it and the value comes first. Never a promotional opener.

## Do not

- Use emojis as bullets, hashtag walls, or engagement bait.
- Use humble-brag framing or fake vulnerability.
- Invent a parable, a composite story, a figure, or a baseline.
- Open with a question, a greeting, or a topic label.
- Stack several asks at the end.
- Write a generic template post: a stock opener, or any AI pattern listed in `core-principles.md` section 9.
- Copy a sampled post's wording, structure beat for beat, or figures. The formulas are patterns; the content comes from the draft.

## Pre-save checklist

- [ ] One archetype is chosen, and the body follows one skeleton using only the draft's material
- [ ] One reader and the person they would forward it to are clear
- [ ] First line is a specific claim with a concrete noun or number, sits inside the preview, and is not a question
- [ ] Line 2 removes an objection, raises the stakes, or opens a loop the body closes, or plainly carries the next fact when the draft supports neither
- [ ] It contains a concrete detail, a first-hand element (as the `core-principles.md` gap check defines it), and at least one proof element from the draft
- [ ] The draft's limits or trade-offs are stated where it gives them
- [ ] It makes one point, and no line runs past about 20 words or paragraph past 3 lines
- [ ] Every contrarian claim is backed by the draft and acknowledges its cost
- [ ] One list marker, used consistently; no Markdown, no Unicode bold
- [ ] The close is one question tied to the content, or nothing; no bait, no stacked asks
- [ ] No hashtags unless `voice.md` uses them; promotion only if the draft supplies it, at the end
- [ ] It sounds like the author read aloud, per `voice.md`
- [ ] It fits what `voice.md` says the author knows

## Final-message items

Do not put these in the file. Add them to the final chat message, one short line each:

- The archetype chosen and the signal it is built to earn (comments, saves, reposts).
- A visual suggestion: the saveable image (diagram, screenshot, chart, or cheat sheet) the draft supports, with any exact words it needs, or "none supported by the draft".
- Key numbers that lack a baseline in the draft, if any.
