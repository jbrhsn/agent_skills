---
name: social-post-writer
description: Turn a rough idea, brain dump, transcript or draft into a finished post for LinkedIn, X/Twitter (post, thread, long post, Article) or Medium (article) through a staged pipeline (plan, draft, claim, structure, hook or title, visual + AI image prompt, edit). Use whenever the user wants to write, rewrite, adapt, improve, or critique a LinkedIn post, tweet, X thread, or Medium story, or its hook, title, carousel, or image, even if they don't say "skill" or "framework".
---

# Social Post Writer

Turns raw input into a publish-ready post for **one** platform per run: LinkedIn, X, or Medium. Covers writing only: no profile work, scheduling, or analytics.

## Rules that apply at every stage

1. **Never invent specifics.** Numbers, client results, stories, credentials, quotes and screenshots come from the user. If missing, insert `[ADD: what's needed]` and list it in the output.
2. **The user's point of view is the product.** AI organizes, structures and critiques; it does not supply the opinion.
3. **No gap, no post.** Every post needs a distance between what the reader expects and what the user claims. See [principles](references/principles.md).
4. **The platform profile is the authority on platform facts.** Limits, folds, formats, hashtags, links, image sizes and policy come only from the loaded profile, cited as "profile §N". Never apply one platform's numbers to another.
5. **No AI tells.** Apply the anti-slop list in [edit](references/edit.md) plus profile §8 to every draft, hook, title and comment.

## Step 0: Choose the platform and the mode

1. **Platform.** If the user named LinkedIn, X/Twitter (tweet, thread) or Medium, use it. Otherwise ask, in either mode; don't infer it, because a wrong guess means a full rewrite. One platform per run; for a second platform, run the skill again (see entry points).
2. **Load the profile** and keep it loaded for the whole run:

   | Platform | Profile |
   |---|---|
   | LinkedIn | [platforms/linkedin](references/platforms/linkedin.md) |
   | X | [platforms/x](references/platforms/x.md) (assume Premium unless the user says free) |
   | Medium | [platforms/medium](references/platforms/medium.md) (long-form article) |

3. **Mode.** Ask which mode the user wants unless they already said:
   - **Interactive:** stop at each gate (G1–G4) and wait for approval.
   - **Autonomous:** run all stages, don't stop, and list every assumption at the top of the output.

If the input is too thin to find a claim (Stage 3 fails), stop and ask in either mode.

## The pipeline

Load each reference only when its stage starts. Fill [post-brief](assets/post-brief.md) as you go; it carries outputs between stages. For a complete calibration demonstration, see [example-walkthrough](references/example-walkthrough.md).

| # | Stage | Load | Output | Gate |
|---|---|---|---|---|
| 1 | Plan | [plan](references/plan.md) → [reach-formats](references/reach-formats.md) if growth post on LinkedIn/X | Bucket, platform format, reader, action | — |
| 2 | Draft | [draft](references/draft.md) | Organized raw material + gaps list | — |
| 3 | Claim | [claim](references/claim.md) + [principles](references/principles.md) | One-sentence claim, gap, emotion | **G1** approve claim |
| 4 | Structure | [structure](references/structure.md) (branch A post · B thread · C long-form) | Full body with CTA | — |
| 5 | Hook | [hook](references/hook.md) (+ §6b title/subtitle for long-form) | 3–5 hooks or title pairs, one recommended | **G2** pick hook |
| 6 | Visual | [visual](references/visual.md) → [image-prompt](references/image-prompt.md) | Format + visual concept + prompt + alt text/caption | **G3** approve concept |
| 7 | Edit | [edit](references/edit.md) + [qa-checklist](assets/qa-checklist.md) + run `uv run scripts/validate_post.py --platform <platform>` | Final post | **G4** final review |

**Order matters:** write the body (4) before the hook or title (5). The hook is pulled from the body.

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
| An existing post to adapt to another platform ("turn my LinkedIn post into a thread") | 1 (format only; keep bucket, reader, action) then 3 with the post as the draft | 1, 3–7 for the target platform |
| "Write me a hook" / "a title" | Ask for the full post; then 5 | 5, 7 (hook only) |
| "Image prompt for this post" | 6 | 6 |
| "Critique / review my post" | 7 (critic mode, no rewrite) | 7 |

## Output

Deliver using [output-template](assets/output-template.md). Always include: platform and format, final post (thread posts separated by `---`; Medium as Markdown), validator result, hook or title alternatives, visual + image prompt + alt text/caption (if any), `[ADD]` items still open, platform policy notes, and (autonomous mode) assumptions made.

## File map

```
references/  principles · plan · reach-formats · draft · claim · structure
             hook · visual · image-prompt · edit · example-walkthrough
references/platforms/  linkedin · x · medium   (profiles, §1–§10 in fixed order)
assets/      post-brief · image-prompt-template · qa-checklist · output-template
scripts/     validate_post.py (deterministic length, fold, structure & slop checker; --platform required)
```

All paths are relative to this file. Run the validator from this skill's directory. If your environment can't open files on demand, load every file above at the start instead (only the one platform profile you need).
