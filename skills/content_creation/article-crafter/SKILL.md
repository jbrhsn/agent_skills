---
name: article-crafter
description: Turn draft.md into a platform-native LinkedIn post, Medium article, or X (Premium) long post/article. Use when asked to write, rewrite, or adapt a draft for LinkedIn, Medium, or X.
---

# Article Crafter

Turns `draft.md` into `linkedin_post.md`, `medium_post.md`, or `x_post.md`
in the same directory as `draft.md`.

This file is plain markdown and works with any coding agent. If your agent has
no skill system, tell it: "Read article-crafter/SKILL.md and follow it."

## Inputs

- `draft.md` (required, never modify it)
- `article-crafter/voice.md` (required; if missing, ask the user for 2-3 writing samples or tell them to fill in the template)
- Target platform: LinkedIn, Medium, or X. If not stated, ask.
- Optional: audience, goal, length, constraints.

## Output mapping

| Target   | File               | Reference to load        |
|----------|--------------------|--------------------------|
| LinkedIn | `linkedin_post.md` | `references/linkedin.md` |
| Medium   | `medium_post.md`   | `references/medium.md`   |
| X        | `x_post.md`        | `references/x.md`        |

If the output file already exists, do not overwrite it. Save as `<name>_v2.md`
(then `_v3`, and so on) and say so.

## Workflow

1. Read `draft.md` fully and `voice.md`.
2. **Gap check.** Read `references/core-principles.md` (section "Gap check").
   If the draft lacks a clear thesis, concrete specifics, or a real story/example,
   ASK the user up to 5 short, specific questions, then wait. Do not invent
   anything. If you cannot ask interactively (non-interactive run), write the
   questions to `notes.md` and stop.
3. Load ONLY the target platform's reference file. Do not read the other two.
4. Write the piece using `core-principles.md` + the platform file + `voice.md`.
5. Read `references/quality-control.md` and run the checks. Fix failures.
   Maximum 2 revision passes. If it still fails, deliver anyway and list
   the failures in your final message.
6. Write the output file.

## Rules

- Never invent statistics, quotes, results, names, or personal experiences.
- Preserve the author's claims and voice. Improve delivery, not meaning.
- The output file contains publishable text only: no scores, notes, or commentary.
- Gaps, caveats, and unsupported claims go in your final chat message, not the file.
- Write only the requested platform unless the user asks for several.
- If several are requested, finish and quality-check each one independently.

## Final message (keep it short)

- Output filename
- Unsupported claims or factual gaps, if any
- Quality checks that failed after revision, if any
