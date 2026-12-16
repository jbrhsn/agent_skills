# linkedin-resource-drop (skill, trial 1)

**Request:** Adapt draft.md for LinkedIn.

**Executor reply:**

Saved: linkedin_post.md, at <work>/2026-12-16-haiku/r2/ws/wbc05e60d/linkedin_post.md (project root is that workspace; the draft folder is the same). The LinkedIn checker (`check_output.py`) passed with no line or paragraph issues.

Goal: your answer "1" was taken as the goal: the reader downloads the free playbook and checks their own batch jobs against its six parts.

Platform: LinkedIn, archetype A7 Resource drop, built to earn reactions and saves. Metric to watch: reactions plus comments as a share of followers at 24 hours.

Gaps: the draft's note asking to claim "saves 90% of compute" is unsupported, so I left it out of the post. The draft gives no baseline for the $12,000 figure, and the post does not state one.

Failed checks: none known.

Visual: none is supported by the draft beyond the playbook itself. A cover graphic or a picture of the six-part contents list would fit, but it needs a design tool.

Rewrite these yourself: none. The post reuses the draft's own sentences, with only the layout changed.

Want AI image prompts for this post? Ask with the number of images.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r2/prompts/wbc05e60d.txt
Read: <work>/2026-12-16-haiku/r2/skill/article-crafter/SKILL.md
Bash: cd <work>/2026-12-16-haiku/r2/ws/wbc05e60d && find . -maxdepth 3 | sort && echo --- && cat draft.md 2>/dev/null; echo ---; cat voice.md 2>/dev/null
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && ls -R references | head -50 && grep -n -i -A25 "gap check" references/core-principles.md | head -80
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && cat references/linkedin.md && echo ======= && cat references/linkedin-archetypes.md && echo ====== && cat references/quality-control.md && ls scripts 2>/dev/null
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && sed -n '20,200p' references/linkedin.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && cat references/quality-control.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && awk '/^## /{p=0} /Resource drop/{p=1} p' references/linkedin-archetypes.md | head -120; echo ====; grep -n "^## \|^### " references/linkedin-archetypes.md | head -40; echo ====; grep -n -i -A30 "Pre-save checklist" references/linkedin.md | head -60; echo; grep -n -i -A15 "Final-message items" references/linkedin.md | tail -20; sed -n 1,30p references/images.md | head -0; ls <work>/2026-12-16-haiku/r2/skill/article-crafter/scripts 2>/dev/null
Write: <work>/2026-12-16-haiku/r2/ws/wbc05e60d/linkedin_post.md
Bash: cd <work>/2026-12-16-haiku/r2/skill/article-crafter && python3 scripts/check_output.py <work>/2026-12-16-haiku/r2/ws/wbc05e60d/linkedin_post.md; echo "exit $?"
```
