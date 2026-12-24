# Worked Examples

Nineteen runs that show how the workflow branches. The topics are illustrative; learn the branch, not the wording.

Contents: 1 Normal run · 2 Thin draft · 3 No draft, no voice profile · 4 X format choice · 5 Audience and goal missing · 6 Images without a count · 7 Idea mining, short notes · 8 Idea mining, a series · 9 Writing from a scaffold · 10 Brainstorming, no notes · 11 LinkedIn tie-break · 12 Virality review · 13 Rewrite from a review · 14 YouTube, faceless · 15 YouTube, the user overrides · 16 Story check, a how-to with a moment · 17 Story check, none · 18 Only a topic · 19 One half missing, plus a correction

## 1. Normal run: LinkedIn, nested draft, existing output

**Request:** "Adapt `clinic/q3/draft.md` for LinkedIn."

**State:** `clinic/q3/draft.md` is a clinic manager on cutting no-show appointments from 18% to 7% with SMS reminders, with one patient story. A filled `voice.md` is in the project root. `clinic/q3/linkedin_post.md` already exists from an earlier run.

**Branches taken:** Steps 1-3 pass with no questions; `voice.md` is read from the project root, not from `clinic/q3/`. The draft closes with "what I would tell other clinic managers", so audience and goal are known and step 4 asks nothing. The gap check passes: one point, real numbers, a real story. Load `references/linkedin.md`. The point rests on what happened in the author's own clinic, so the family is Story. No career move, near-miss with a tool built afterwards, or personal struggle fits, and the draft answers a shared frustration (missed appointments) from experience with something staff can do, so the archetype is row 16 (fear, then reassurance). Only the "A16. Fear, then reassurance" section of `references/linkedin-archetypes.md` is read; the voice profile places the author outside data, AI, and Web3, so "Niche notes" is skipped.

**Result:** Writes `clinic/q3/linkedin_post_v2.md` in the draft folder, not the project root (about 230 words, hook within the first 140 characters with the 18% to 7% result, line 2 raising the stakes, the patient story as proof, ends on a question clinic staff can answer from experience). The final message names the file, says it saved a `_v2` because `linkedin_post.md` existed, names the archetype and the signal it targets, suggests the clinic's own before and after chart as the image if the draft has the data, gives the metric to watch (reactions plus comments as a share of followers at 24 hours), and lists no failed checks.

## 2. Edge case: thin draft

**Request:** "Turn my draft into a Medium article."

**State:** `draft.md` says remote work "changes everything about team culture" and "the data is clear", with no numbers, examples, or story. `voice.md` is filled.

**Branches taken:** Step 5 looks for the author and finds neither an experience nor a point of view, so the full interview in `references/author-interview.md` replaces the gap-check questions. The vague lines become its material. Step 4 has no audience or goal, so the message states one assumption instead of asking two option questions.

**Result:** No output file yet. The agent sends one message, then waits:

Quick ones:

1. How long have you worked remotely, and in how big a team?
2. "The data is clear": which data, your own team's or something you read?
3. Which team ritual died first when you went remote?
4. What do people say about remote culture that you disagree with?
5. What would you never go back to?

Open ones, a few rough sentences each:

6. Tell me about one day when remote work clearly helped or hurt your team. What happened?
7. What would you tell a manager about to decide on this?

"I'm assuming this is for managers setting a remote policy, so they rethink one ritual. Correct me if not."

The author answers five and skips two. The agent appends the five to the end of `draft.md` under `## From the author`, word for word, and writes from that file.

## 3. No draft, no voice profile

**Request:** "Write an X post about our launch."

**State:** The project root has no `draft.md` and no `voice.md`.

**Branches taken:** Step 1 finds no draft, but the request gives a topic, so the run continues with only a topic. Step 2 finds no `voice.md`, so it copies `assets/voice.template.md` to `<project root>/voice.md`. Step 5 calls for the full interview.

**Result:** One message, then wait: "I created `voice.md` in your project root; please fill it in and remove `TEMPLATE` from its title. And tell me about the launch:", followed by the interview (what launched and when, the number they watched that day, what nearly went wrong, what they cut, who it is for, then the open ones). No `x_posts.md` is written yet, and nothing about the launch is invented.

## 4. X format choice

**Request A:** "Make X posts from `draft.md`." The user named no format. The draft (the data engineer's incremental-load story) holds four angles: the 6 hours to 40 minutes result, the $12,000 bug, the "stop redoing work" reframe, and the overlap-window fix. Write 4 posts to `x_posts.md`, each in its own `text` code block: a result story (follow), a receipt-plus-verdict on the bug (share), an observation-plus-reframe (reply), and an item-to-benefit list of the fix's steps (save). Every hook is 12 words or fewer and none is a question. Under each code block sit the notes: job, the evidence to attach (the run-time dashboard screenshot only if the draft mentions one, else "None in the draft"), an image suggestion, and a warm-up line such as: search X for "incremental loads", open the 2-3 most recent posts, reply with something real, then post. No posting times.

**Request B:** "Give me a short tweet from `draft.md`." The user explicitly asked for a short post, so each post in `x_posts.md` is at most 280 characters, counted.

**Request C:** "Write an X post and make it long." The user explicitly asked, so write one long post (1,200-3,500 characters) to `x_posts.md` with the same note block.

No request triggers a format question. The final message states the number of posts and the angle of each. If the draft had one angle only, write 2 posts through different structures and say so.

## 5. Audience and goal missing

**Request:** "Adapt `draft.md` for LinkedIn."

**State:** `draft.md` is a data engineer on replacing a nightly full rebuild with incremental loads: 6 hours to 40 minutes, a $12,000 bug, a real story. It never says who should read it or what they should do. `voice.md` is filled.

**Branches taken:** Steps 1-3 pass. Step 4 finds neither a named reader group nor a goal. The gap check passes, so the only questions are the two option questions, built from the draft alone.

**Result:** No output file yet. The agent asks one message, then waits:

1. Who is this for? (a) Data engineering leads weighing a bigger cluster (recommended), (b) Engineers who run nightly batch jobs, (c) Finance or analytics teams who depend on the dashboards, (d) Other (tell me)
2. What should they do afterwards? (a) Check whether their own jobs redo work they already did (recommended), (b) Save the overlap-window fix for their own loads, (c) Reply with how they handled late-arriving rows, (d) Other (tell me)

Once answered, the run continues at step 6. The answers steer the hook and ending only; they add no facts about the author.

## 6. Images requested without a count

**Request:** "Turn `draft.md` into a Medium article, with images."

**State:** `draft.md` is a teacher on replacing weekly quizzes with one-minute exit tickets: failing grades fell from 11 to 4 students in one term, with a story about a student who finally asked for help. It names other secondary-school teachers as readers and says they should try one exit ticket next week. `voice.md` is filled.

**Branches taken:** Step 3 sees images mentioned with no number, so it reads only the "Image count" table in `references/images.md` and asks: "How many images? (a) 1 cover (recommended), (b) cover + 1 inline, (c) cover + 2 inline, (d) None, (e) Other (tell me)". Audience, goal, and the gap check pass, so that is the only question. The user picks (b). In `references/medium.md`, the draft is a change to the teacher's practice, not a designed experiment, and no news peg, analogy, dataset in tension, walkthrough, list, correction, paradox, or contrarian claim fits, so the archetype is claim, proof, takeaway (the last row). The agreed goal is to try one exit ticket next week, which is neither a reply nor a save, so the default Authority game stands.

**Result:** Writes `medium_article.md`, then reads `references/medium-publishing.md` and writes `medium_notes.md`: the topic is Other, so the first choice is to self-publish; the paywall default applies; the story settings, visual plan, and one follow-up from the student story are filled from the draft. Then step 10 writes `image_prompts.md` in the same folder with two prompts from the finished article: a 16:9 cover showing a single paper slip on an empty desk (a metaphor for "one minute is enough"), and an inline 3:2 illustration after the subhead about the student who asked for help, with no face detail. No on-image numbers, since the 11-to-4 change is clearer in the text. The final message names both Medium files, the publication pick, the paywall decision, and `image_prompts.md`. Had the request been "with a cover image", the count is 1 and nothing is asked. Had it not mentioned images, no question and no `image_prompts.md`, only the final-message offer line.

## 7. Idea mining: short notes

**Request:** "Mine post ideas from `notes/q3.md` into `ideas/`."

**State:** `notes/q3.md` has 9 lines: a real export failure with its fix, a vague line that data quality matters, a team offsite, and some errands. `ideas/` does not exist. There is no `series.md`.

**Branches taken:** Mining mode, so `references/idea-mining.md` applies and `voice.md` is not read. The vague line fails Specific and the offsite and errands fail Traceable to any lesson. Only the export failure passes, and it holds one idea, so the count is one and nothing is padded.

**Result:** Creates `ideas/` and one folder, `ideas/block-exports-when-row-counts-jump/draft.md`, with no platform named and nothing under `## Your draft`. The final message lists the folder, says only one idea passed and why the vague line was left out, and says to write the draft and then ask for LinkedIn, Medium, X, or a YouTube video.

## 8. Idea mining: a series

**Request:** "Come up with post ideas from `notes.md` for `series/`."

**State:** `series/series.md` describes 100 Days of Data and AI, numbered as Day N, with no career topics. `series/day-11-named-table-owners/` already exists. `notes.md` holds named table owners, a late-rows bug, a SQL assistant test, and a hiring story.

**Branches taken:** `series.md` is in the target folder, so it applies. Named owners repeats Day 11 and the hiring story is off theme, so both are left out and reported. The two others are reshaped for the series' readers.

**Result:** Creates `series/day-12-.../draft.md` and `series/day-13-.../draft.md`, each with a `**Series:**` line, and leaves `series.md` and Day 11 untouched. Had the request given no notes, the agent would brainstorm instead (example 10), with prompts fitted to the series' theme and none about careers; `series.md` alone is never a source of ideas.

## 9. Writing from a scaffold

**Request:** "Adapt `series/day-12-late-rows/draft.md` for LinkedIn."

**State A:** Nothing is written under `## Your draft`. **Result:** No post yet. The agent runs the full interview, starting from the scaffold's "What to add" questions, and offers to wait if the author would rather write the draft. Answers are appended under the heading, and the post is written from them.

**State B:** The author wrote their story under the heading. The `**For:**` line names a reader and a goal, and `**Series:**` says Day 12. **Branches taken:** Step 4 asks nothing. The gap check runs on the author's text only. Step 7 reads `series/series.md` and follows its format. A figure that appears only in `**From your notes:**` stays out of the post. **Result:** Writes `linkedin_post.md` in the Day 12 folder and leaves `draft.md` unchanged.

## 10. Brainstorming: no notes

**Request:** "Give me post ideas about onboarding new engineers. Put them in `ideas/`."

**State:** No notes are named or present. `ideas/` does not exist, and there is no `series.md`.

**Branches taken:** Mining mode with no notes, so `references/idea-prompts.md` applies. The topic comes from the request. It picks 6 prompts across Mistakes, Audience questions, How-to, Myths, Tools and resources, and Turning points, asks them in one message with the "point me to your notes instead" line, and waits. Nothing is created yet.

**Result:** The author answers four prompts and skips two. The agent saves the four answers verbatim to `ideas/brainstorm.md`, then mines that file: two answers pass the idea tests, one restates another and is merged, and one is a topic label with no story. It creates two idea folders whose quotes and numbers come only from the answers. The final message names `ideas/brainstorm.md`, the two folders with their categories, and why the other two answers were left out. In a non-interactive run, the six prompts go in the final message and nothing is created.

## 11. LinkedIn tie-break: a draft that fits two families

**Request:** "Adapt `draft.md` for LinkedIn. I want people to reply with how their team decides."

**State:** `draft.md` is a data engineer who moved into an AI engineering role. It says they expected the model to be the hard part and it was the data, and it compares building an internal retrieval tool (their own estimate: 3 engineers for 6 weeks) against a $400-a-month vendor, ending with when building still wins. `voice.md` is filled and does not list hashtags.

**Branches taken:** The request names the goal (replies) and the draft names data engineers moving into AI work, so step 4 asks nothing. In `references/linkedin.md` Step 1, the draft holds a Story row in full (13, lesson from a career move) and an Argument row in full (5, contrarian with maths). The tie-break maps "reply with how their team decides" to comments; row 5 is built to earn comments and row 13 saves, so the archetype is row 5. Only the "A5. Contrarian with maths" section and the AI part of "Niche notes" are read from `references/linkedin-archetypes.md`. The maths uses only the draft's inputs, with no derived break-even month.

**Result:** Writes `linkedin_post.md` with a Command hook against building by default, the cost inputs as arrow items, the draft's "when building still wins" line, and one question about the reader's own numbers. The career-move story stays as one credibility line, not a second skeleton. The final message names the archetype and its comments signal, says the tie-break chose it over the career-move lesson, suggests a two-column cost table for a chart tool, and gives the metric to watch: comments that answer with a real experience, at 24 hours.

## 12. Virality review of a post with no draft

**Request:** "How viral is `linkedin_post.md`? Rate it."

**State:** The project root holds `linkedin_post.md`, which the author wrote themselves: it says the team "cut our warehouse bill massively" by skipping unchanged models, with no figure, ends on "Thoughts?", and carries two hashtags. There is no `draft.md`. A filled `voice.md` lists no hashtags.

**Branches taken:** Review mode, so `references/virality.md` applies and the writing workflow does not. With no draft, the post is the only fact source. No goal is stated, so the "Built for" line is inferred and marked so. The post follows row 17 (problem, solution, proof, reframe) without a proof beat. The hook is a specific claim (Present), but "massively" is not a number, so Substance and Proof rate Weak. "Thoughts?" and the hashtags are reach-killers.

**Result:** Writes `linkedin_post_virality.md` with 10 scored rows, 9.5 points, so 4.5/10, Needs work (the reach-killers would cap it there anyway). The improvements open with the reach-killers, both Ready (cut "Thoughts?" and end on the post's own last line; delete the hashtags), then "Needs you: what was the bill before and after?" instead of a suggested figure. `linkedin_post.md` is untouched. The final message gives the rating, the top 3 improvements, the question, and the offer to rewrite.

## 13. Rewrite from a review

**Request:** "Rewrite the post using the virality review. Skip the questions."

**State:** `linkedin_post.md`, `linkedin_post_virality.md` with 5 Ready fixes and 1 Needs you item, `draft.md`, and a filled `voice.md`, all in the project root.

**Branches taken:** Improve, in `references/virality.md`. The request says to skip the questions, so nothing is asked. The 5 Ready fixes are applied, and every other sentence stays as written. A Ready fix that restores the $12,000 bug from the draft passes the truth check, because the draft holds it.

**Result:** Writes `linkedin_post_v2.md` and leaves the post and the review untouched. No new review is written. The final message lists fixes 1-5 as applied, the open question, and the offer to review the new version.

## 14. YouTube: faceless video from a draft

**Request:** "Turn `draft.md` into a faceless YouTube video."

**State:** `draft.md` is a bakery owner on why the busiest day lost money: Saturday sales were the highest of the week, but they baked for a queue that left at 11 and binned 60 loaves. A filled `voice.md` exists.

**Branches taken:** YouTube mode, so `references/youtube.md` applies and the post workflow does not. The type is known, so the setup message skips it. It confirms the viewer (a small food business owner who judges days by sales) and offers three directions: a mystery ("Our Best Day Was Losing Us Money", recommended because the draft holds the clues in order), a problem to fix (how to count waste by the hour), and a Short on the 60 loaves alone. It asks one question: what did you change, and what happened the next Saturday? The user replies "the mystery, and we cut the last bake, waste fell to 12 loaves".

**Result:** `youtube_script.md` holds only spoken paragraphs and opens on the full bin, not on the bakery's history. The check script gives 610 words, about 4 minutes, and the start times. `youtube_visuals.md` covers every line with no presenter in any beat: a till total climbing in the left half while a bin fills in the right, then a clock stopping at 11. `youtube_seo.md` rates five titles, from 9 down to 5, with the plain search phrase at 5 and used in the description instead. The final message says the chapter times are estimates.

## 15. YouTube: the user overrides the advice

**Request:** "Write a talking-head script from `notes.md`. Start with 'Hey everyone, welcome back', and call it 'My Honest Review of Standing Desks'. Just write it."

**State:** `notes.md` holds six months of the author's own notes on one desk, including a wobble above 110 cm. `voice.md` is missing.

**Branches taken:** "Just write it" skips the setup message. The greeting and the title are the user's choices, so both are used as given. The wobble goes straight after the greeting, so the opening still shows something specific early. With no `voice.md`, the script uses the phrasing in the notes.

**Result:** All three files, with the greeting intact and talking-head framing in the visuals. The user's title is in the ratings table with an honest 6 beside four alternatives, and it stays the working title. The final message mentions once that the greeting delays the hook by about two seconds, and offers to set up `voice.md`. It doesn't ask the user to reconsider.

## 16. Story check: a how-to with a moment in it

**Request:** "Turn `draft.md` into a Medium article with a cover image."

**State:** `draft.md` is a school librarian's guide to choosing books with reluctant readers: five steps, with results from one term. Halfway down: "One boy returned the same book three times unread before I asked him about it." A filled `voice.md` exists.

**Branches taken:** The reader wants the method, so the story can't be the Spine. But without the boy, "ask before you recommend" is a tip anyone could write, so it passes the removal test: Touch. The draft has the event and not the moment, so one gap-check question is "What did he say when you asked?" The author answers: "He said, 'I like carrying it.'" `references/storytelling.md` is read with `references/medium.md`. "He looked down, embarrassed" was rejected, because the author never said it.

**Result:** The article opens on the third return and his line, states the method by paragraph 4, keeps the five steps as they were, and closes on him, using what the draft says he borrowed next. The cover shows a book with an uncracked spine beside a return slip stamped three times. The final message says "Story: opens and closes on the boy; the steps stay a guide".

## 17. Story check: none

**Request:** "Adapt `draft.md` for LinkedIn."

**State:** `draft.md` lists 12 free datasets for practising SQL, one line each on what it is good for. It opens with a paragraph on how the author fell in love with data at university.

**Branches taken:** The archetype is row 7 (resource drop). Readers came for the list, and the university paragraph explains nothing about these datasets, so removing it costs nothing: None. `references/storytelling.md` isn't read, and no question is asked to dig for a story.

**Result:** The post opens on the count and who it is for. The final message says "Story: none, since readers want the list; I left out the university paragraph". If the author replies "keep it", it goes back in.

## 18. Only a topic

**Request:** "Write a LinkedIn post about running a book club at work."

**State:** No draft. A filled `voice.md` exists.

**Branches taken:** Only a topic, so the full interview: 5 short questions, 2 open ones, and one assumed audience (someone about to start one). The answers are short, but one aside stands out: "nobody finishes the book. best session was the one where nobody had." The open answer names that session but not what happened in it, so one follow-up: "What did you talk about instead?"

**Rejected:** asking "Did people enjoy it?", since "yes" gives nothing to write with; opening on "Book clubs build stronger teams", which anyone could write, and adding a figure on workplace reading from research, because the author's own point doesn't rest on one.

**Result:** Creates `draft.md` with the topic as its title and the answers under `## From the author`, unedited. The post's thesis is the aside, not the topic: the club works because finishing is optional. The final message names both files. Had the author skipped every question, no post would be written, and the message would say why.

## 19. One half missing, plus a correction

**Request:** "Turn `draft.md` into a Medium article. Check my facts."

**State:** `draft.md` is a nurse's account of a ward moving from paper to tablet charts, with good first-hand detail. It never says what they think of the change, and it dates a national guideline to 2019. A filled `voice.md` exists.

**Branches taken:** Experience is there and a point of view is not, so no full interview: one question joins the gap check, "Would you go back to paper for anything, and why?" The user asked for a fact check, so the agent opens the guideline and finds it is from 2021. The date isn't the main point, so there is no need to stop and ask.

**Result:** The answer goes under `## From the author` and the date, with its link, under `## Corrections`, both at the end of `draft.md`. The line that says 2019 stays as the author wrote it. The article uses 2021 and builds its verdict on the answer. The final message says what was added to the draft and which fact changed.
