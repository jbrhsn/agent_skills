# Worked Examples

Six runs that show how the workflow branches. The topics are illustrative; learn the branch, not the wording.

## 1. Normal run: LinkedIn, nested draft, existing output

**Request:** "Adapt `clinic/q3/draft.md` for LinkedIn."

**State:** `clinic/q3/draft.md` is a clinic manager on cutting no-show appointments from 18% to 7% with SMS reminders, with one patient story. A filled `voice.md` is in the project root. `clinic/q3/linkedin_post.md` already exists from an earlier run.

**Branches taken:** Steps 1-3 pass with no questions; `voice.md` is read from the project root, not from `clinic/q3/`. The draft closes with "what I would tell other clinic managers", so audience and goal are known and step 4 asks nothing. The gap check passes: one point, real numbers, a real story. Load `references/linkedin.md` only. No news item, field opinion, repeating pattern, free asset, overlooked tool, or checklist fits, and the draft answers a shared frustration (missed appointments) from experience, so the archetype is row 8 (fear, then reassurance), skeleton D.

**Result:** Writes `clinic/q3/linkedin_post_v2.md` in the draft folder, not the project root (about 230 words, hook within the first 140 characters with the 18% to 7% result, line 2 raising the stakes, the patient story as proof, ends on a question clinic staff can answer from experience). The final message names the file, says it saved a `_v2` because `linkedin_post.md` existed, names the archetype and the signal it targets, suggests the clinic's own before and after chart as the image if the draft has the data, and lists no failed checks.

## 2. Edge case: thin draft

**Request:** "Turn my draft into a Medium article."

**State:** `draft.md` says remote work "changes everything about team culture" and "the data is clear", with no numbers, examples, or story. `voice.md` is filled.

**Branches taken:** Step 4 finds no audience or goal and prepares option questions (see example 5). Step 5 marks the draft thin: no concrete specifics, no story, and "the data is clear" needs evidence the draft lacks.

**Result:** No output file. The agent asks everything in one message, then waits:

1. What data are you referring to: a survey, your own team's numbers, or something else?
2. Is there one moment where remote work clearly changed how your team worked?
3. Who is this for? (a) Managers deciding on a remote policy (recommended), (b) Individual contributors, (c) Founders of small teams, (d) Other
4. What should they do afterwards? (a) Rethink one team ritual (recommended), (b) Save it as a checklist, (c) Reply with their own experience, (d) Other

## 3. Setup failure: no draft, no voice profile

**Request:** "Write an X post about our launch."

**State:** The project root has no `draft.md` and no `voice.md`.

**Branches taken:** Step 1 finds no source draft. Step 2 finds no `voice.md`, so it copies `assets/voice.template.md` to `<project root>/voice.md`. Step 3 passes (X was named).

**Result:** One message, then stop: "I created `voice.md` in your project root; please fill it in and remove `TEMPLATE` from its title. I also need a source draft: which file should I use, or can you write a rough first draft in `draft.md`?" No `x_posts.md` is written, and nothing about the launch is invented.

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

**Branches taken:** Step 3 sees images mentioned with no number, so it reads only the "Image count" table in `references/images.md` and asks: "How many images? (a) 1 cover (recommended), (b) cover + 1 inline, (c) cover + 2 inline, (d) None, (e) Other (tell me)". Audience, goal, and the gap check pass, so that is the only question. The user picks (b). In `references/medium.md`, no news peg, everyday analogy, dataset in tension, tool walkthrough, paradox, change of mind, or contrarian claim fits, so the archetype is row 8 (claim, proof, takeaway) and the game is Boost.

**Result:** Writes `medium_post.md`, then step 10 writes `image_prompts.md` in the same folder with two prompts from the finished article: a 16:9 cover showing a single paper slip on an empty desk (a metaphor for "one minute is enough"), and an inline 3:2 illustration after the subhead about the student who asked for help, with no face detail. No on-image numbers, since the 11-to-4 change is clearer in the text. The final message names the archetype and game, suggests an SEO title, description, and five tags, and gives the visual plan and publish settings. Had the request been "with a cover image", the count is 1 and nothing is asked. Had it not mentioned images, no question and no `image_prompts.md`, only the final-message offer line.
