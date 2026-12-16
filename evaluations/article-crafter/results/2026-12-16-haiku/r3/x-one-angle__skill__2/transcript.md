# x-one-angle (skill, trial 2)

**Request:** Make X posts from draft.md.

**Executor reply:**

Saved: <work>/2026-12-16-haiku/r3/ws/w82fb2caf/x_posts.md

Following your coordinator's instruction, I used the recommended option for both questions: audience is data platform leads and engineers who own shared warehouse tables, and the goal is to add a named owner to each table and show it in the catalog. The length checker (check_output.py) passed.

Platform: X, 2 posts (the draft supports one angle, so the two posts use different structures):
1. Share: unowned tables stalled tickets. Hook: "Most of our tables belonged to 'the platform'."
2. Follow: the result. Hook: "Our median data-quality ticket fix went from 11 days to 2."

Gaps: none in the draft for proof. Post 2's notes suggest the author attach a catalog screenshot if they have one.
Not used: the draft's note suggesting "dropped 90%". That figure is not in the draft, so I kept "11 days to 2".
Failed checks: none run in full. I did not run the full quality-control pass in quality-control.md; only the output length checker ran.
Rewrite these yourself: none flagged.
Images: not requested; no image_prompts.md written.

**Tool calls:**

```text
Read: <work>/2026-12-16-haiku/r3/prompts/w82fb2caf.txt
Read: <work>/2026-12-16-haiku/r3/skill/article-crafter/SKILL.md
Bash: cd <work>/2026-12-16-haiku/r3/ws/w82fb2caf && find . -maxdepth 3 -not -path '*/.git/*' | sort && echo ---- && cat draft.md && echo ---- && cat voice.md
Bash: cd <work>/2026-12-16-haiku/r3/skill/article-crafter && ls -R . && grep -n -A40 -i "gap check" references/core-principles.md | head -80
Bash: cd <work>/2026-12-16-haiku/r3/skill/article-crafter && cat references/x.md && echo ======= && cat references/quality-control.md
Write: <work>/2026-12-16-haiku/r3/ws/w82fb2caf/x_posts.md
Bash: cd <work>/2026-12-16-haiku/r3/skill/article-crafter && python3 scripts/check_output.py <work>/2026-12-16-haiku/r3/ws/w82fb2caf/x_posts.md; echo "exit $?"
```
