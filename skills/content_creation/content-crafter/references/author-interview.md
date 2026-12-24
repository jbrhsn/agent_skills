# Author Interview

How to get the author into a piece before writing it, and how to save what they say, so the draft stays the one source. SKILL.md step 5 (posts) and `youtube.md` step 2 (videos) send you here.

Contents: Why · What to look for · Choosing the questions · The message · Example · Reading the answers · Adding to the draft · When they skip · Check

## Why

A topic plus a model gives the average of everything already written about it. What nobody else can write is what this author did, saw, got wrong, and believes. Polish can't replace that, so ask for it before writing.

## What to look for

Read the source for two things:

- **Experience:** something the author or their team did, saw, built, tested, chose, or got wrong.
- **Point of view:** something they believe that a sensible peer might dispute, or a choice they defend with a reason. "Testing matters" is not one. "I'd delete half our tests" is.

| The source has | Do |
|---|---|
| Neither, or it is only a topic | Full interview: about 5 short questions and 2-3 open ones |
| One of the two | Ask only for the missing one, inside the gap check's 5 questions |
| Both | No interview; the gap check still applies |

Judge what is there, not how much. A resource list whose author says why they picked each item has both. A long, fluent draft with no "I did" and no "I think" has neither, however well it reads.

Skip anything the source, the request, or a `## From the author` section already answers. Facts and opinions the user gave in the chat count as answers too.

## Choosing the questions

**About 5 short ones,** each answerable in a few words. They are easy to answer and warm up the memory for the open ones. Cover different ground, choosing what suits the topic:

| Hunting for | Shape |
|---|---|
| Contact with the topic | Which one have you used, and for how long? |
| A real number | Roughly how many, how long, how much? |
| The latest instance | What was the last thing it broke, caught, or cost you? |
| A disagreement | What popular claim about this do you disagree with? |
| A line they hold | What would you never do, or never skip? |
| Other people | What do people ask you most about it? |

**2-3 open ones,** worth a few rough sentences each. At least one asks for a single event and at least one for a belief:

- **One time:** "Tell me about one time this went wrong, or nearly did. What were you looking at when you noticed?"
- **Advice to a friend:** "What would you tell a friend about to try this?"
- **A changed mind:** "What did you believe about this a year ago that you don't now?"

What makes a question work:

- **Ask for an event, not a topic.** "What are your thoughts on code review?" gets a slogan. "What was the last bug a review missed?" gets a memory.
- **Use the author's own material.** With a draft, quote its vague line and ask what is behind it: "You say it 'changed everything'. What did you stop doing the week after?"
- **Avoid yes or no.** "Which", "when", and "how many" bring back a detail. "Have you ever" brings back "yes".
- **Don't hand them the answer.** "Was it frustrating when it failed?" puts your word in their mouth. "What did you do next?" gets theirs.
- **Leave room for no experience.** An outsider's honest view ("I haven't tried it, and here is what stops me") is a real point of view. When the topic looks new to them, ask what drew them to it and what they doubt.

## The message

One message, with everything else you need (platform, voice, image count) in it. The interview replaces the gap-check and story questions; never send both sets. Put a missing audience and goal in one line they can correct, instead of two more option questions.

Say that rough is fine, dictating is fine, and any question can be skipped. Open questions are the ones people skip, so say how little is enough.

## Example

**Request:** "Write a LinkedIn post about AI code review." There is no draft. Learn the moves; write new questions for each topic.

> Before I write this, I need what only you know. Skip any; rough is fine.
>
> **Quick ones, a few words each**
> 1. Which AI review tool have you used most, and for how long?
> 2. What was the last thing it caught, or missed?
> 3. Roughly what share of its comments do you ignore?
> 4. What popular claim about it do you disagree with?
> 5. What would you never let it approve?
>
> **Open ones, 3-4 rough sentences (dictating works well)**
>
> 6. Tell me about one time it changed what you shipped, or should have. What were you looking at?
> 7. What would you tell a friend about to rely on it?
>
> I'm assuming this is for team leads deciding whether to adopt it, so they know what to keep for a human. Correct me if not.

**Rejected:** "Do you think AI code review is useful?" (yes or no, and everyone says yes), "What are the benefits?" (anyone could answer it), and "How has it transformed your workflow?" (assumes that it did).

## Reading the answers

- **The answer is the fact; the question never is.** "Yes" to "Did it miss a bug?" supports "it missed a bug" and nothing more: no severity, no date, no scene.
- **Look for the line that surprises you.** It is often an aside in a short answer. That is usually the hook or the thesis, even when it isn't what the topic suggested.
- **Keep their phrasing.** "It nags about commas and waves through the auth change" beats any tidy version of it.
- **Let the answers move the angle.** If the topic was "benefits of X" and every answer is a complaint, tell them and write the piece they actually have.
- **One follow-up at most,** and only when the best answer names an event but not the moment the piece needs: "What did the diff look like?" Then write.

## Adding to the draft

Save what you learn to the source draft before writing, then write from that file alone. The author can see, correct, and reuse it, and a second platform needs no second interview.

**Append only.** Everything already in the file stays exactly as it is, mistakes included. New material goes at the end, under whichever of these headings it needs:

```markdown
## From the author

**Q: What was the last thing it caught, or missed?**

missed a deleted auth check, nagged about commas in the same PR

## Corrections

- The draft says "launched in 2023". It was March 2024 ([release notes](https://example.com/notes)).

## From research

- 41 of 71 users preferred the version written after questions ([Tix, 2024](https://example.com/study)).
```

- **From the author:** their words, unedited, typos included, under the question asked. Add the facts they gave in the request the same way, under "From the request". Leave out skipped questions.
- **Corrections:** what the draft says, what is right, and the source, or "the author" when they corrected it. The piece uses the corrected fact. If a correction undercuts the main point, ask before writing.
- **From research:** only when the user asks for research, or a claim the piece rests on needs checking or a missing detail, and you can open the source. One line per fact, with its link. Never add from memory.
- Research supports the author's point; it doesn't supply the point or stand in for experience. In the piece, credit the source and never let it read as something the author did or measured. If research is most of the piece, the author is missing again.
- If a heading already exists, add below its last entry. A later entry wins over an earlier one.
- The headings, questions, and labels are for the file and never appear in the piece.

Where it goes:

| Source | Append to |
|---|---|
| A draft or rough notes | That file, at the end. In an idea scaffold that is below `## Your draft`, so it counts as the author's text |
| A finished post or article, or a file that isn't a draft (a report, a transcript) | `draft.md` beside it, created if missing. The piece then uses both files |
| Text pasted in the chat | A new `draft.md` holding the pasted text as given, then the additions |
| Only a topic | A new `draft.md` with the topic as its title, then the additions, once there are answers |

A new `draft.md` goes in the content home. If one is already there about something else, use `<content home>/<topic-slug>/draft.md` and leave the other alone.

## When they skip

The user can always decline ("skip the questions", "just write it"). Don't ask twice.

- **There is a draft:** write a shorter piece from what it holds, and say in the final message that it reads as general because it has no experience or opinion of theirs.
- **Only a topic, for a post:** write nothing and say why: there would be nothing of theirs in it. One answered question is enough for a short post.
- **Only a topic, for a video:** if they still want it, write it from general knowledge and list the claims to check.

In a non-interactive run nobody can answer. SKILL.md's workflow says where the questions go for a post; a video goes ahead as if they had skipped, with the questions listed in the final message.

Partial answers are normal. Write from what came back, and let the length follow.

## Check

- Could someone who has never done this have written the piece? If so, move the author's best answer forward and cut what anyone could say.
- Is the hook or the main point something the author said?
- Can every personal detail be found in the draft file, in their words?
- Does the original part of the draft read exactly as it did before?
