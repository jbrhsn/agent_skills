# Worked Examples

Five runs that show how the workflow branches. The topics are illustrative; learn the branch, not the wording.

## 1. Normal run: LinkedIn, nested draft, existing output

**Request:** "Adapt `clinic/q3/draft.md` for LinkedIn."

**State:** `clinic/q3/draft.md` is a clinic manager on cutting no-show appointments from 18% to 7% with SMS reminders, with one patient story. A filled `voice.md` is in the project root. `clinic/q3/linkedin_post.md` already exists from an earlier run.

**Branches taken:** Steps 1-3 pass with no questions; `voice.md` is read from the project root, not from `clinic/q3/`. The draft closes with "what I would tell other clinic managers", so audience and goal are known and step 4 asks nothing. The gap check passes: one point, real numbers, a real story. Load `references/linkedin.md` only.

**Result:** Writes `clinic/q3/linkedin_post_v2.md` in the draft folder, not the project root (about 230 words, hook within the first 140 characters, ends on a question clinic staff can answer from experience). The final message names the file, says it saved a `_v2` because `linkedin_post.md` existed, and lists no failed checks.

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

**Result:** One message, then stop: "I created `voice.md` in your project root; please fill it in and remove `TEMPLATE` from its title. I also need a source draft: which file should I use, or can you write a rough first draft in `draft.md`?" No `x_post.md` is written, and nothing about the launch is invented.

## 4. X format choice

**Request A:** "Make an X post from `draft.md`." The user named no format, so write a long post (1,200-3,500 characters, plain text, with the first ~280 characters working as a standalone post) to `x_post.md`.

**Request B:** "Give me a short tweet from `draft.md`." The user explicitly asked for a short post, so write at most 280 characters to `x_post.md`.

Neither request triggers a format question. The final message states the format used.

## 5. Audience and goal missing

**Request:** "Adapt `draft.md` for LinkedIn."

**State:** `draft.md` is a data engineer on replacing a nightly full rebuild with incremental loads: 6 hours to 40 minutes, a $12,000 bug, a real story. It never says who should read it or what they should do. `voice.md` is filled.

**Branches taken:** Steps 1-3 pass. Step 4 finds neither a named reader group nor a goal. The gap check passes, so the only questions are the two option questions, built from the draft alone.

**Result:** No output file yet. The agent asks one message, then waits:

1. Who is this for? (a) Data engineering leads weighing a bigger cluster (recommended), (b) Engineers who run nightly batch jobs, (c) Finance or analytics teams who depend on the dashboards, (d) Other (tell me)
2. What should they do afterwards? (a) Check whether their own jobs redo work they already did (recommended), (b) Save the overlap-window fix for their own loads, (c) Reply with how they handled late-arriving rows, (d) Other (tell me)

Once answered, the run continues at step 6. The answers steer the hook and ending only; they add no facts about the author.
