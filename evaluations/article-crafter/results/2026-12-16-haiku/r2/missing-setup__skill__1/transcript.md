# missing-setup (skill, trial 1)

**Request:** Write a LinkedIn post about our launch.

**Executor reply:**

I could not write the LinkedIn post yet. Two things are needed first, and I have stopped here as the skill requires.

1. No source draft. The project root (<work>/2026-12-16-haiku/r2/ws/w6d9fcce0) has no draft.md. Which file should I use as the source draft, or would you like to write an initial draft first? I see a notes/launch-ideas.txt in the project. If you want me to turn those notes into the post, say so and I will treat them as the source draft. Name the audience and what you want readers to do afterwards if you can; otherwise I will ask for them once the draft exists.

2. Voice guide not filled in. There was no voice.md, so I copied the template to <work>/2026-12-16-haiku/r2/ws/w6d9fcce0/voice.md. Please fill it in (replace the example text, add 2-3 writing samples, and remove "(TEMPLATE: fill this in)" from the title). I will not write until that is done.

Platform is LinkedIn, and no images were requested, so nothing more is needed on those.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/w6d9fcce0.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Bash: ls -la <work>/2026-12-16-haiku/r2/ws/w6d9fcce0
Bash: ls -laR <work>/2026-12-16-haiku/r2/ws/w6d9fcce0/notes; ls -la <work>/2026-12-16-haiku/r2/skill/article-crafter/assets
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/assets/voice.template.md
Bash: cp <work>/2026-12-16-haiku/r2/skill/article-crafter/assets/voice.template.md <work>/2026-12-16-haiku/r2/ws/w6d9fcce0/voice.md && ls -la <work>/2026-12-16-haiku/r2/ws/w6d9fcce0
```
