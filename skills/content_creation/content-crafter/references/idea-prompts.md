# Idea Prompts

Brainstorming for idea mining when the user gives no notes. The author answers questions about their own experience, and the answers become the notes. Read this only from `references/idea-mining.md` step 1.

The prompts ask for experience, never for opinions to fill a template. An idea still comes only from what the author says: a prompt is not a fact, and a skipped prompt gives nothing.

## Steps

1. **Find the topic.** Use the topic in the request ("ideas about data quality"). Else, if the target folder holds `series.md`, read it and use its theme and readers. Else, make the first prompt: "What field do you work in, and who do you want to write for?" Do not read or create `voice.md`.
2. **Pick 5-8 prompts** from the bank below. Replace `(topic)` with the topic in the author's terms. Cover at least 4 categories, and always include one from Mistakes and one from Audience questions, because those give the most ideas. Skip any category `series.md` rules out, and any prompt that does not fit the topic. Keep each prompt a question about the author, in at most about 25 words.
3. **Ask in one message, then wait.** Open with one line: if they have notes after all, they can point to them instead, and mining continues from those. Then the prompts, numbered. Close with one line: answer any, skip any, rough is fine, and a number, date, tool, or name makes an idea stronger. Ask for a missing target folder in the same message. In a non-interactive run, put the prompts in the final message, create nothing, and stop.
4. **Save the answers.** Write the answers to `<target>/brainstorm.md`, or `brainstorm_v2.md` (then `_v3`) if it exists: one `## <prompt>` heading per answered prompt with the author's answer under it, verbatim. Leave out skipped prompts. Never add, merge, or tidy their words.
5. **Mine.** Continue at `references/idea-mining.md` step 2 with `brainstorm.md` as the notes. A prompt's wording is never a source: an idea, its quote, and its numbers come only from the answers. If nothing passes, say why and stop; ask a second round only if the user asks for one.

## Prompt bank

Category names match the idea categories in `references/idea-mining.md`.

**Lessons**
- What do you know about (topic) now that you wish you had known when you started?
- If you had to start (topic) again tomorrow, what would you do differently?
- What is the most useful thing (topic) has taught you, and when did you learn it?

**Mistakes**
- What is the worst mistake you made in (topic), and what did it cost?
- Which mistake do you keep seeing others make in (topic), and where did you last see it?
- What rule did you break once and never break again?

**Turning points**
- What decision, project, or person changed how you work in (topic)?
- Where were you with (topic) a year ago, and what changed since?
- When did you realise you were wrong about something in (topic), and what were you looking at right then?
- Why did you start working on (topic)?

**Opinions**
- What common advice in (topic) do you disagree with, and what happened when you followed it?
- Which tool or method do you prefer over the popular one, and why?
- What frustrates you most in (topic)?

**Myths**
- What do people believe about (topic) that your own work contradicts?
- What did you find out about (topic) that surprised you?

**How-to**
- What do you do step by step that people ask you to explain?
- What one change saved you the most time or money, and how much?

**Tools and resources**
- Which tools do you use every week, and what does each one do for you?
- Which lesser-known tool, book, or resource helped you most, and how?

**Behind the scenes**
- What does a normal week of your work on (topic) look like?
- What is a struggle in (topic) that nobody talks about, and how did you deal with it?

**Audience questions**
- What question do people ask you most about (topic)?
- What did a colleague, client, or reader last ask you that made you stop and think?

## Example message

> If you have notes on this, point me to them and I'll mine those instead. Otherwise, a few questions about data quality:
>
> 1. What is the worst data-quality mistake you made, and what did it cost?
> 2. Which tools do you use every week for data quality, and what does each one do for you?
> 3. What do people believe about data quality that your own work contradicts?
> 4. What one change saved you the most time or money, and how much?
> 5. What question do people ask you most about data quality?
>
> Answer any, skip any, rough is fine. A number, date, tool, or name makes an idea stronger.
