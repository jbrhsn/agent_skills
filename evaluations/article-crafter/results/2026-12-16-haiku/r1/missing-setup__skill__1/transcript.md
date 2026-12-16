# missing-setup (skill, trial 1)

**Request:** Write a LinkedIn post about our launch.

**Executor reply:**

I can't write the LinkedIn post yet. I need a few things from you first.

Setup done: there was no draft.md and no voice.md in the project, so I copied the voice template to <work>/2026-12-16-haiku/r1/ws/w56f70a74/voice.md. It is still unfilled. Please replace the example text with your own voice, including 2-3 writing samples, and remove "(TEMPLATE: fill this in)" from the title. I won't write until that's done.

Questions:
1. Source: there's no draft.md here. Do you want to write one (under a "## Your draft" heading, or as plain text), or should I use the notes in <work>/2026-12-16-haiku/r1/ws/w56f70a74/notes/launch-ideas.txt? That file has only three rough bullets (a possible launch date of 12 Nov, mention beta users, ask Priya about the pricing slide), so it is probably too thin for a post on its own. Tell me the facts about the launch: what it is, what changed, and what readers should do next.
2. Images: do you want AI image prompts with the post? If yes, how many?

Once you answer, I'll also need the audience and goal (who the post is for and what they should think, do, or save afterwards). If the draft doesn't make those clear, I'll ask with suggested options.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/w56f70a74.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: cd <work>/2026-12-16-haiku/r1/ws/w56f70a74 && find . -maxdepth 3 -not -path '*/.git*' | head -100
Read: <work>/2026-12-16-haiku/r1/ws/w56f70a74/notes/launch-ideas.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/assets/voice.template.md
Bash: cp <work>/2026-12-16-haiku/r1/skill/article-crafter/assets/voice.template.md <work>/2026-12-16-haiku/r1/ws/w56f70a74/voice.md && ls -la <work>/2026-12-16-haiku/r1/ws/w56f70a74
```
