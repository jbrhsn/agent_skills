---
name: linkedin-post-writer
description: Turn a rough idea, brain dump, transcript or draft into a finished LinkedIn post through a staged pipeline (plan, draft, claim, structure, hook, visual + AI image prompt, edit). Use whenever the user wants to write, rewrite, improve, or critique a LinkedIn post, hook, carousel, or post image, even if they don't say "skill" or "framework".
---

# LinkedIn Post Writer

Turns raw input into a publish-ready LinkedIn post. Covers writing only: no profile work, scheduling, or analytics.

## Rules that apply at every stage

1. **Never invent specifics.** Numbers, client results, stories, credentials, quotes and screenshots come from the user. If missing, insert `[ADD: what's needed]` and list it in the output.
2. **The user's point of view is the product.** AI organizes, structures and critiques; it does not supply the opinion.
3. **No gap, no post.** Every post needs a distance between what the reader expects and what the user claims. See [principles](references/principles.md).
4. **Mobile first.** Design for the ~140-character mobile fold. See [platform-specs](references/platform-specs.md).
5. **No AI tells.** Apply the anti-slop list in [edit](references/edit.md) to every draft, hook and comment.

## Step 0: Choose the mode

Ask the user which mode they want unless they already said:

- **Interactive:** stop at each gate (G1–G4) and wait for approval.
- **Autonomous:** run all stages, don't stop, and list every assumption at the top of the output.

If the input is too thin to find a claim (Stage 3 fails), stop and ask in either mode.

## The pipeline

Load each reference only when its stage starts. Fill [post-brief](assets/post-brief.md) as you go; it carries outputs between stages. For a complete calibration demonstration tracing raw input to delivered output, see [example-walkthrough](references/example-walkthrough.md).

| # | Stage | Load | Output | Gate |
|---|---|---|---|---|
| 1 | Plan | [plan](references/plan.md) → [reach-formats](references/reach-formats.md) if growth post | Bucket, reader, action, format | — |
| 2 | Draft | [draft](references/draft.md) | Organized raw material + gaps list | — |
| 3 | Claim | [claim](references/claim.md) + [principles](references/principles.md) | One-sentence claim, gap, emotion | **G1** approve claim |
| 4 | Structure | [structure](references/structure.md) | Full body with CTA | — |
| 5 | Hook | [hook](references/hook.md) + [platform-specs](references/platform-specs.md) | 3–5 hooks, one recommended | **G2** pick hook |
| 6 | Visual | [visual](references/visual.md) → [image-prompt](references/image-prompt.md) | Format + visual concept + prompt | **G3** approve concept |
| 7 | Edit | [edit](references/edit.md) + [qa-checklist](assets/qa-checklist.md) + run [validate_post](scripts/validate_post.py) | Final post | **G4** final review |

**Order matters:** write the body (4) before the hook (5). The hook is pulled from the body.

**Loops back (bounded to max 1 retry):**
- Stage 3 can't produce a claim → back to 2 (ask user for more material). If Stage 2 still yields no claim, stop and ask the user directly for their core take.
- Stage 5 finds nothing hookable in the body → back to 3 (the idea is weak, not the wording). Limit: 1 retry. If still unhookable, report the weak premise to the user rather than looping indefinitely.
- Stage 7 finds the claim unsupported → back to 2. Limit: 1 retry. If supporting evidence remains missing, keep the claim conditional, mark gaps as `[ADD: ...]`, and proceed to delivery.

## Entry points

Not every request needs the full pipeline. Start where the input is:

| User gives / asks for | Start at | Still run |
|---|---|---|
| A topic or idea only | 1 | All |
| A brain dump or transcript | 2 | All |
| A written draft to improve | 3 (extract claim from draft) | 3–7 |
| "Write me a hook" | Ask for the full post; then 5 | 5, 7 (hook only) |
| "Image prompt for this post" | 6 | 6 |
| "Critique / review my post" | 7 (critic mode, no rewrite) | 7 |

## Output

Deliver using [output-template](assets/output-template.md). Always include: final post, hook alternatives, visual + image prompt (if any), `[ADD]` items still open, and (autonomous mode) assumptions made.

## File map

```
references/  principles · plan · reach-formats · draft · claim · structure
             hook · visual · image-prompt · edit · platform-specs · example-walkthrough
assets/      post-brief · image-prompt-template · qa-checklist · output-template
scripts/     validate_post.py (deterministic mobile fold, character & slop checker)
```

All paths are relative to this file. If your environment can't open files on demand, load every file above at the start instead.
