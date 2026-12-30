# The same thinking for different goals

Read the section for your case. Each says what "something crude works early" and "measure first" become there, and what usually goes wrong.

- [Building something](#building-something)
- [Exam or certificate](#exam-or-certificate)
- [Job interview](#job-interview)
- [Craft: writing, speaking, design, music, language](#craft)
- [Habit or practice: money, time, fitness](#habit-or-practice)
- [Curiosity, no deadline](#curiosity)
- [Levels, if someone wants them](#levels)

## Building something

- **First result:** the whole chain in its poorest form, from input to output, on the learner's own data. One hard-coded step is fine.
- **First measure:** a set of real cases with the expected result, made before the first improvement. Keep a part of them locked away for the final test: no task before it may use or show them, and it is run once. For each change in between use the open part. Both parts contain every sort of case.
- **Later chapters:** one weakness each, shown by the measure.
- **Often forgotten:** who may see what, hostile input, saying "I don't know", cost, what happens when a service is down, and how a mistake is noticed after release.

## Exam or certificate

- **Look up first:** the current exam code, the official guide with its domains and weights, number of questions, minutes, pass mark, the free official practice questions. Codes change every few years.
- **Verdict:** compare the hours with what is usual for someone at this level. If they have a third of it, say that passing is unlikely, and what would make it likely.
- **First result and first measure are the same:** a short test with official questions on day 1 or 2. It shows the format and which domains to spend the hours on.
- **`deadline` and `decision_point`:** a mock result halfway at which the date is kept or moved, and until when moving is free of charge.
- **Spend the hours by weight times weakness.** Name what is skipped. A plan that lists every service or chapter with equal time is a table of contents.
- **Questions from the first week on,** a few every day or two: 5 to 10, on the topic of that day, then on older ones. Reading without questions feels like progress and is not. Put their number into `questions`; the script names every stretch without any.
- **`practice_source`:** say where these questions come from. The learner's own cards don't count: they ask only what one already knows. If you found no good free set, say so openly and what to look for.
- **Conditions:** who may sit the exam, how to book, until when it can be moved. A plan is worthless if the learner is not admitted.
- **A full mock needs its full time in one block:** set `"long": true` and tell the learner to keep that day free, or split it openly into two halves. The review of the mistakes takes about as long again and is a task of its own.
- Set `session_minutes`, so that the script makes the plan by day.
- **Short sessions:** one decision between similar things ("which of the three, and why") teaches more than five definitions.

## Job interview

- **First result:** one question in the real format, with a clock, recorded or written, on day 1.
- **First measure:** the list by which interviewers judge (read real descriptions of the role), used on that first answer.
- **Half of the hours is practice in the real format,** aloud or with a clock, the last quarter with another person.
- Stories from their own work are a chapter of their own. Never invent any for them.
- Skip what the role does not ask, even if it is interesting. Test: would someone ask this in the first two rounds?

## Craft

Writing, speaking, design, photography, music, a language.

- **First result:** one complete small piece in the first session: a two-minute talk recorded on the phone, one published paragraph, one short conversation.
- **First measure:** a list of three to five yes-or-no questions, used on that piece and on one by somebody good. Keep the first piece: comparing it with the last is the best proof.
- **Repeat the whole more often than you polish parts.** Each chapter makes one more complete piece with one thing in focus.
- **Real people early.** A piece that nobody else has seen or heard teaches half as much. Say who, and what to ask them ("tell me in one sentence what I said", not "how was it?").
- The final test has an audience or a reader and a number.
- Nerves or shame are often the real obstacle: raise the stakes in small steps, alone, one friend, five people, the real thing. **The step with the first other person is in week 1 or 2** (`first_audience`), short and friendly; whoever prepares alone until the end has practised everything except the difficult part.

## Habit or practice

Money, time, sleep, fitness.

- **First measure comes first:** a week of only writing down what happens, changing nothing.
- **First result:** the smallest version that takes under five minutes a day.
- **Tasks are experiments:** what do I change, for how long, what do I expect, what happened? One at a time.
- Plan the bad week: what is the least that still counts? A chapter on restarting is worth more than one on theory.
- Hours are small and spread over weeks. Checks count days ("12 of 14 days"), not knowledge.
- Health, law and money with real risk: say where a professional is needed, and set no diet, dose or investment.

## Curiosity

- Without a time given, plan a first stretch of 6 to 12 hours, and say so. No complete curriculum.
- **First result:** something to see, hear, taste or try today.
- The final test can be "explain it to a friend so that they ask a further question" or "decide which of these three I want to go on with".
- Lay out two or three directions at the end, each in one line, instead of planning them.

## Levels

Leave them out by default: checks say more. If the user wants levels such as junior and senior, set `profile` to `technical`, `craft`, `practice` or `exam` and `tier_count` from 1 to 4, or `custom` with your own `tiers`. The chapter field `tiers` then says what each level means there.
