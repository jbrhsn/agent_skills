# The author in the script

A topic plus a model gives the average of every video already made about it. What nobody else can say is what this person did, saw, got wrong and believes. Ask for it before writing, then tell it so that the viewer stands there too.

Contents: What to look for · Asking · Saving the answers · Telling a true moment · One moment, told twice

## What to look for

- **Experience:** something they or their team did, built, tested, chose or got wrong.
- **Point of view:** something a sensible peer might dispute. "Testing matters" is not one. "I'd delete half our tests" is.

Neither there, or only a topic: ask about 5 short questions and 2 open ones. One missing: ask only for that one, inside the setup message. Both there: ask nothing. Judge what is there, not how much; a long, fluent draft with no "I did" and no "I think" has neither.

## Asking

One message. Say that rough is fine, dictating is fine, and any question can be skipped. An example for "a video about AI code review"; write new questions for each topic:

> **Quick ones, a few words each**
> 1. Which tool have you used most, and for how long?
> 2. What was the last thing it caught, or missed?
> 3. Roughly what share of its comments do you ignore?
> 4. What popular claim about it do you disagree with?
> 5. On camera, faceless, or your screen?
>
> **Open ones, 3-4 rough sentences**
>
> 6. Tell me about one time it changed what you shipped, or should have. What were you looking at?
> 7. What would you tell a friend about to rely on it?

- **Ask for an event, not a topic.** "Your thoughts on code review?" gets a slogan. "What was the last bug a review missed?" gets a memory.
- **Avoid yes or no, and don't hand them the answer.** "Was it frustrating?" puts your word in their mouth. "What did you do next?" gets theirs.
- **No experience is an answer too.** "I haven't tried it, and here is what stops me" is an honest point of view.
- **Look for the line that surprises you,** often an aside. It is usually the hook, even when it isn't what the topic suggested. If every answer is a complaint, the video is the complaint.
- **One follow-up at most,** when the best answer names an event but not the moment: "What did the diff look like?"

## Saving the answers

Put them into the source before writing, so that the user can correct them and nothing is asked twice. Only ever add at the end; what the user wrote stays exactly as it is. With only a topic, make `draft.md` in the video's folder.

```markdown
## From the author

**Q: What was the last thing it caught, or missed?**

missed a deleted auth check, nagged about commas in the same PR
```

Their words stay unedited. The answer is the fact, the question never is: "yes" to "Did it miss a bug?" supports that and nothing more. Corrected facts go under `## Corrections` and sourced ones under `## From research` with a link; never add research from memory, and never let it sound like something the user did.

## Telling a true moment

Someone wants something, it pushes back, and they come out seeing it differently. Events alone are a report. The moment, the words spoken and the feelings are the user's; if a scene needs a detail the source lacks, ask or leave it out.

- **Find the change:** "At first ___. By the end ___." If both halves name an activity, dig for the belief underneath.
- **Join the beats with "but" or "so".** Where only "and then" fits, cut the beat.
- **Slow down once.** Give the one moment that matters its room: what was seen, said, done. Summarise the rest.
- **Start at the moment,** not on the morning before it.
- **Show the feeling, don't name it.** "I'd reread the same line of my notes four times" beats "I was nervous".
- **Keep stakes their true size.** "It cut my editing from an hour to 20 minutes" is believed; "it changed my life" isn't.
- **Keep one big question open** from the first 30 seconds to the end, and close each small one as the next opens. Let the turn land; explaining a surprise kills it.
- **Plant an image early and bring it back changed.** Decide the last line before the first.
- **Avoid worn phrases:** "Then it hit me", "Little did I know", "That's when everything changed".

A Short holds one person, one tension, one turn. A second of any is another Short.

## One moment, told twice

Invented for illustration; learn the move, never reuse the content. **Draft:** "Testing backups is important. We had an issue where a restore failed and we lost two days of orders. The backup job had been showing green for eight months." **Asked:** "What did you see when you opened the backup?" **Answer:** "0 bytes. I refreshed the folder, like that would help."

**Long video:** opens on the refresh, then the question: how can a job that failed say it worked? The green tick is on screen from the start and returns at the end beside a row count.

**Short:** "This backup has been green for eight months. Watch what happens when I open it."

**Rejected:** opening on "Testing backups is important", because everyone agrees and nobody leans in. "My heart was pounding", because the author never said it.
