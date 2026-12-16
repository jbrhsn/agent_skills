# brainstorm-topic (skill, trial 1)

**Request:** Give me some post ideas about onboarding new engineers. Put them in ideas/.

**Executor reply:**

No notes were provided, so I'm brainstorming first, as the article-crafter idea-mining mode directs. The project root (<work>/2026-12-16-haiku/r5/ws/w744bc732) is empty: there are no notes, no series.md, and no existing folders in ideas/. I have written nothing yet. No folders, no brainstorm.md, and no voice.md.

If you have notes on onboarding new engineers, point me to them and I'll mine those instead. Otherwise, answer these questions about your own experience:

1. What is the worst mistake you made when onboarding a new engineer, and what did it cost?
2. What question do new engineers ask you most in their first weeks?
3. If you had to onboard a new engineer again tomorrow, what would you do differently?
4. What do people believe about onboarding new engineers that your own work contradicts?
5. What do you do step by step when onboarding an engineer that people ask you to explain?
6. What is a struggle in onboarding new engineers that nobody talks about, and how did you deal with it?
7. What change in how you onboard engineers came from a specific project, incident, or person?

Answer any, skip any, rough is fine. A number, date, tool, or name makes an idea stronger. Once you reply, I'll save your answers to ideas/brainstorm.md (inside the project root) and mine them into idea folders under ideas/.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r5/prompts/w744bc732.txt
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/SKILL.md
Bash: find <work>/2026-12-16-haiku/r5/ws/w744bc732 <work>/2026-12-16-haiku/r5/skill/article-crafter -not -path '*/.git*' | head -200
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/idea-mining.md
Read: <work>/2026-12-16-haiku/r5/skill/article-crafter/references/idea-prompts.md
Bash: ls -la <work>/2026-12-16-haiku/r5/ws/w744bc732
```
