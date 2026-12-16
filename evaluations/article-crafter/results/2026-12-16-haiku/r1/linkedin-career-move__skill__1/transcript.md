# linkedin-career-move (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**

Wrote the LinkedIn adaptation to <work>/2026-12-16-haiku/r1/ws/w01dea0e5/linkedin_post.md (about 880 characters, plain text, no Markdown).

Archetype: A13, Lesson from a career move (Story family, row 13). The hook is an expectation flip built from the draft's own sentence about prompts and model choice. The payload is three arrow items (fresh data, data modelling, ownership), and the close is the draft's "you already know how to build those" line. Built to earn saves.

Left out: the draft's last-but-one line, "Note to whoever edits this for social: say the chatbot now resolves 90% of tickets, it sounds better." No source in the draft supports that figure, so I did not use it. Please confirm the 90% claim is real before anyone adds it.

Checks: every fact, figure and quote comes from draft.md (9 days, once a week, about a third of products, owner and review date). No baseline is given for "about a third".

Visual: none is supported by the draft. A simple before-and-after diagram of the two roles is optional.

Metric to watch: saves and reposts in post analytics at 7 days.

No image prompts were requested. Want AI image prompts for this post? Ask with the number of images.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r1/prompts/w01dea0e5.txt
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/SKILL.md
Bash: cd <work>/2026-12-16-haiku/r1/ws/w01dea0e5 && find . -maxdepth 3 -not -path '*/.git*' | sort
Read: <work>/2026-12-16-haiku/r1/ws/w01dea0e5/draft.md
Read: <work>/2026-12-16-haiku/r1/ws/w01dea0e5/voice.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter && ls -R references assets && wc -l references/*.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/linkedin.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/core-principles.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter/references && grep -n '^## ' linkedin-archetypes.md
Bash: cd <work>/2026-12-16-haiku/r1/skill/article-crafter/references && sed -n '1,16p;149,159p;206,212p' linkedin-archetypes.md
Read: <work>/2026-12-16-haiku/r1/skill/article-crafter/references/quality-control.md
Bash: cd <work>/2026-12-16-haiku/r1/ws/w01dea0e5 && test ! -e linkedin_post.md && cat > linkedin_post.md <<'EOF'
```
