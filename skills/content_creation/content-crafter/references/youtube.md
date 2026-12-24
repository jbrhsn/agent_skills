# YouTube Video Flow

Turns a draft, rough notes, a finished post, or just an idea into three files the user can record, edit, and upload from:

| File | Holds | Used by |
|---|---|---|
| `youtube_script.md` | Only the words to be spoken, start to finish | Pasted into a voice generator, or read from a teleprompter |
| `youtube_visuals.md` | What is on screen for every spoken line, and where | Whoever records and edits |
| `youtube_seo.md` | Rated titles, thumbnail concepts, description, chapters, tags, upload settings | Whoever uploads |

This file covers the flow and the script. `references/youtube-production.md` covers the other two files; read it at step 6.

Contents: The user drives · Flow · Setup message · What makes a script work · Opening · Body · Ending · Writing for the ear · By video type · Script file · Check · Final message

## The user drives

Everything here is a default with a reason, not a rule. Offer options, recommend one, and say why in a line. Then do what the user picks, including a choice this file argues against: a greeting, a question hook, a long recap, a 20-minute runtime, a title you rated low. If you see a real cost, say it once in one sentence and carry on with their version. Don't refuse, don't argue twice, and don't quietly "correct" it in the files. They know their channel; this file knows averages.

The one thing you can't supply is the user's life. Their results, stories, and numbers come from them. When the video needs one, ask, or write it as an open example ("say you have three orders"). A made-up teaching example is fine when it is plainly an example and its arithmetic is right.

## Flow

1. **Read the source:** the file the user names, else `draft.md` in the content home. Notes, a finished post or article, or pasted text also work. For a `## Your draft` scaffold, SKILL.md "Idea scaffolds" applies. With only a topic, the interview supplies the source.
2. **Look for the author.** If the source lacks an experience of theirs or a point of view, read `references/author-interview.md` and follow it. Send a full interview before the setup message, with the video type question in it, because directions built from their answers are ones no other channel can offer. For a question or two, use the setup message. Append the answers to the draft and write from that file. If they would rather go without, or said to just write it, carry on: with only a topic, write from general knowledge and list the claims to check.
3. **Read `voice.md`** in the content home. If it is missing or unfilled, say so and offer two ways on: fill in the template, or paste a paragraph that sounds like them. If they want neither, write in a plain spoken voice.
4. **Send the setup message** below, unless the request already settles it or says to just write. In a non-interactive run, take your recommended options and say so.
5. **Write the script** to `youtube_script.md`, then run `uv run <skill-dir>/scripts/check_output.py <file>`. It flags anything a voice generator would read out by mistake, and prints the runtime and the start time of each paragraph.
6. **Read `references/youtube-production.md`**, then write `youtube_visuals.md` and `youtube_seo.md`, using those start times.
7. **Check** all three files (see "Check"), and run the same script on the other two: it finds spoken lines with no visual, and chapters YouTube would ignore. Without uv, compare by eye. Then send the final message.

All three go in the draft folder and share one version suffix (`_v2`, `_v3`) when earlier ones exist. If the user wants only one of the files, write only that one. For an edit to a file from this session, change what they asked for and update the other two where they no longer match.

## Setup message

One message, short enough to answer in a line ("faceless, B, but with C's title"). Leave out what you already know.

1. **Video type:** on camera, faceless, or a mix of camera and screen; long video or Short. Recommend one from the material: demos suit a mix, a concept that can be drawn suits faceless, a single surprise suits a Short.
2. **Viewer and promise:** one line to confirm. "For an analyst whose total doesn't match finance's. Afterwards they can spot a double-counted sum." A viewer is a person at a moment, not "developers". If the promise needs "and" twice, it is two videos; say so.
3. **Three directions.** Each has a working title, the first spoken line, the shape, and the extra: what they get beyond what the title made them expect. Make the three truly different, not one idea reworded. When the source holds a real change or failure, make one of them story-led. Mark one as recommended, with the reason.
4. **Up to 3 questions** about gaps only the user can fill, such as a real number or what went wrong. After a full interview, leave these out.

Settle the working title before writing: the script has to keep a promise, so the promise comes first.

## What makes a script work

**A script is a promise, kept a little better than expected.** The viewer clicks with a picture of what they will get and compares the video with it from the first second. Match it and they stay. Beat it and they trust the next title. So decide two things first: what do they expect, and what will they not see coming?

The extra usually comes from a test the user ran, a failure they lived through, an example small enough to check by hand, an analogy that makes the idea click, or a common view they can fairly argue with. If every point is one the top videos on the topic already make, tell the user and ask for one of these.

**Shape.** Pick one main shape so viewers can feel where they are:

| Shape | Flow | Suits |
|---|---|---|
| Problem to fix | symptom, cause, fix, check | tutorials, debugging |
| Mystery | odd result, clues, explanation | faceless explainers |
| Build | goal, obstacles, working result | project videos |
| Experiment | question, method, results, verdict | comparisons |
| List | independent points | tips, tools |
| Story | normal, disruption, change | failures, career |

**Story.** Run the "Story check" in SKILL.md once the direction is settled. Most videos earn at least a Touch: a cold open on the moment it broke, or one failure in the middle. For Spine or Touch, read `references/storytelling.md` before writing. A tutorial with no first-hand moment can still borrow the pull of a story by treating the problem as the obstacle: it resists, one fix fails, the next one holds.

**Order.** Could a viewer watch point 4 without point 2? If yes, put strong points early: second best, then best, then the rest. If no, keep the logical order and tease the ending early.

**Mediocre moves to avoid:** explaining the topic before showing the problem; a hook that could open any video; narration that sounds like an article read aloud; points joined by "next" and "also"; a story where everything works first time; padding to reach a length.

## Opening

Spend the most effort here, because the steepest loss of viewers comes in the first minute. In about 30 seconds, answer four questions. One sentence can answer two.

| Question in their head | Example |
|---|---|
| Am I in the right place? | "This query says we made seven hundred and fifty dollars. We made three hundred and fifty." |
| Why should I care? | "There's no error, so you'd believe it." |
| Is there something I don't know? | "The popular one-word fix is a trap." |
| Where is this going? | "We'll use three orders, small enough to check by hand." |

A weak hook gets better when the vague word becomes the actual thing:

| Generic | Specific |
|---|---|
| "This mistake is costing you." | "If your password is in your Git history, deleting the file doesn't remove it." |
| "Struggling with this? You're not alone." | "Your model scores ninety-eight percent in the notebook. Then real users arrive." |
| "Everything you know is wrong." | "Your side project doesn't need microservices. It needs one server and a backup." |

To disagree with a common belief, state it so fairly that its supporters would nod, admit where it is right, then turn.

Greetings, "before we get started", and asking for a subscribe usually cost viewers here, because nothing has been given yet. A credential earns one line only when it answers a doubt.

## Body

- **Claim, show, meaning.** Say it simply, prove it on screen, then say what it changes for the viewer. Drafts often stop after "show". "A cache is a saved answer. First visit, two seconds. Second visit, instant. So the real question is how old an answer you can live with. A blog post? A day. A bank balance? Don't."
- **Answer the question they have right now.** After each point, write down what the viewer is thinking. That is the next point. After "the join copied Ana's order", they think "how would I spot that in a big table?"
- **Join points with "but" and "so".** "We added a login. But it forgot everyone on refresh. So we needed a database."
- **Reopen at each seam.** A finished section feels like a place to leave. "The query is right now. It also takes forty seconds." Do this at real turns only; constant teasing feels like a trick.
- **Let something fail.** A fix that seems to work and then breaks is the honest way to add tension to a technical topic. Use one the source holds or that anyone can reproduce.
- **Close every loop you open,** and every couple of minutes say where you are: "We can detect it. We still haven't fixed it."
- **Name things after showing them.** "Ana's order got copied three times. That's called a fan-out."

## Ending

Deliver the promised result, compress the lesson into one line worth remembering, then point to one next step. A recap list tells people they can go. Several asks compete, so pick one that fits the goal: a specific related video, one free resource, or one easy question. To send them on, open a new gap: "That works for one join. With three, it gets strange." A product fits best right after the problem it solves; remind the user to disclose paid promotion.

## Writing for the ear

The viewer can't reread, so a draft's sentences usually need reshaping even when they were good on the page. Keep the user's opinions, examples, and favourite phrases; change the sentence, not the claim.

| Move | Page | Ear |
|---|---|---|
| One idea per sentence | "The API, which needs a key, returns JSON." | "The API returns JSON. It needs a key." |
| Strong word last | "Security is the reason we do this." | "We do this for one reason. Security." |
| Concrete | "Performance improved significantly." | "It went from nine seconds to one." |
| One person | "Some of you may have seen this." | "You've probably seen this." |
| Numbers as spoken | "48.7% of users churned." | "Almost half the users left." The exact figure goes on screen. |

- Say what code does, never its syntax: "Take every order. Attach its items. Add up the totals." The screen shows the rest.
- Vary sentence length. A run of equal short sentences sounds as robotic as a run of long ones.
- Cut what makes text sound generated: the pattern list in `core-principles.md` section 9 applies here too.

## By video type

| Type | What carries it | Script note |
|---|---|---|
| On camera | Presence and judgment | Leave room for reactions ("That's... not right."). If the user goes stiff when reading, offer bullets for the demos and full sentences for the opening, turns, and ending |
| Faceless | Words and visuals | Every line needs something to draw. Put opinions in the writing, since there is no face to carry them; interchangeable, template-like videos also risk YouTube's monetisation policy |
| Camera and screen | Trust, then proof | Face for the hook, the mistake, and the opinion; screen for whatever must be seen |
| Short (up to 3 minutes) | First line and one idea | 30-45 seconds is about 75-110 words. Surprise, proof, reason, takeaway, close. Start mid-situation. A last line that runs into the first is a bonus, not a goal |

About 150 spoken words fill a minute: 5 minutes is 750 words, 8 minutes is 1,200. Demos need silence, so plan fewer. Let the promise set the length unless the user sets it.

## Script file

`youtube_script.md` is spoken words and nothing else: no title, headings, speaker labels, timestamps, stage directions, brackets, bold, links, or code. A voice generator reads all of those aloud. Everything else lives in the visuals file.

- Break paragraphs where a speaker would breathe or the picture would change. A blank line is the only pause mark.
- Write what the mouth says: "dot env", "ninety-eight percent", "three times faster".
- Leave names and acronyms in normal spelling, and put hard ones under "Voice notes" in the visuals file.
- If a gap is still open, write around it and report it. Never leave a placeholder that could be read out.

## Check

Read the script once as the viewer and once aloud in your head. Fix what fails, unless the user chose it.

- Do the title, the opening, and the ending describe the same video?
- Could the first line open only this video?
- Could someone who has never done this have written it? If the author gave answers, is one of them in the opening, the turn, or the extra?
- Does the viewer get something the title didn't lead them to expect?
- Does each point have a claim, something to see, and a meaning?
- Is every loop closed, and is any idea explained twice?
- If it tells a story, is there one moment the viewer could picture, and does the ending return to the opening?
- Is every fact from the source or the user, or listed for checking? Has the code been run, or is it flagged as not run?
- Does every spoken line have a visual? Does each title hold up against what the script delivers?

If the user brings a finished script and asks for a rating or review, answer these questions about it in chat, quote the weakest lines, and suggest the three changes that matter most. `virality.md` is for posts.

## Final message

Short, dropping empty items:

1. **Saved:** the three paths, anything added to the draft, the word count, and the estimated runtime.
2. **Choices I made:** anything you decided that the user may want to change, such as the video type or the title.
3. **Check before recording:** facts from general knowledge, code not run, gaps.
4. **Next:** one line offering the most useful follow-up, such as a Short cut from this video or AI image prompts for the thumbnail.
