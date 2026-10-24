---
name: article-crafter
description: Turn a source draft (draft.md by default) into a platform-native LinkedIn post, Medium article, or X (Premium) long post in the author's voice. Use when asked to write, rewrite, or adapt a draft for LinkedIn, Medium, or X.
---

# Article Crafter

Turns a source draft into `linkedin_post.md`, `medium_post.md`, or `x_post.md` in the draft folder, written in the voice defined by the project's `voice.md`.

**Out of scope:** other platforms (Substack, newsletters, blogs, Threads, Bluesky) and proofreading. For another platform, tell the user this skill supports only LinkedIn, Medium, and X, and continue with ordinary writing help if they still want it. For proofreading, edit normally without this skill.

## File locations

- **Project root** means the root of the current Git repository, or the current working directory if it is not inside one.
- **Draft folder** means the directory that contains the source draft, however deep it is. Example: for `posts/2026/launch/draft.md`, the draft folder is `posts/2026/launch/`.
- Every file this skill writes goes in the draft folder: the output file, its `_v2`/`_v3` copies, and `notes.md`. Never write them to the project root or the current directory unless that is the draft folder.
- `voice.md` is the only exception: always read or create it at `<project root>/voice.md`. Never look for it in, or copy it into, the draft folder.

## Inputs

- Source draft (required, never modify it): the file the user names; otherwise `draft.md` in the project root.
- `voice.md` in the project root (required). The template lives at `assets/voice.template.md` in this skill; never read the template as the author's voice.
- Target platform: LinkedIn, Medium, or X (required).
- Optional: audience, goal, length, constraints.

## Output mapping

| Target   | File               | Reference to load        |
|----------|--------------------|--------------------------|
| LinkedIn | `linkedin_post.md` | `references/linkedin.md` |
| Medium   | `medium_post.md`   | `references/medium.md`   |
| X        | `x_post.md`        | `references/x.md`        |

If a file this skill writes (an output file or `notes.md`) already exists in the draft folder, do not overwrite it. Save as `<name>_v2.md` (then `_v3`, and so on) and say so.

## Workflow

If a branch below is unclear, read `references/examples.md` for four worked runs.

Steps 1-3 can each require a question. Collect every question from steps 1-3 and ask them in one message, then wait. If you cannot ask interactively (non-interactive run), list the questions in your final message and stop.

1. **Source draft.** Use the file the user named, else `draft.md` in the project root. If neither exists, ask the user which file to use as the source draft, or to write an initial draft first. Done when the source draft is read in full.
2. **Voice.** Read `voice.md` in the project root.
   - Missing: copy `assets/voice.template.md` to `<project root>/voice.md`, tell the user you created it, and ask them to fill it in.
   - Title still contains `TEMPLATE`: the template is unfilled. Ask the user to fill it in and remove `TEMPLATE` from the title.
   - Done when a filled `voice.md` is read in full.
3. **Platform.** If the user did not name LinkedIn, Medium, or X, ask. Done when the target is known.
4. **Gap check.** Read `references/core-principles.md` and apply its "Gap check" section to the source draft. If the draft is thin, ask the user up to 5 short, specific questions and wait; in a non-interactive run, write the questions to `notes.md` in the draft folder and stop. Do not invent anything. Done when the draft passes, or when the user has answered (treat answers as source material alongside the draft).
5. Load ONLY the target platform's reference file. Do not read the other two.
6. Write the piece using `core-principles.md`, the platform file, and `voice.md`.
7. Read `references/quality-control.md` and run the checks. Fix failures. Maximum 2 revision passes. If it still fails, deliver anyway and list the failures in your final message.
8. Write the output file in the draft folder. Done when the file exists at `<draft folder>/<output name>`.

## Rules

- Never invent statistics, quotes, results, names, or personal experiences. Example content in the voice template is not the author's; never use it.
- Preserve the author's claims and voice. Improve delivery, not meaning.
- The output file contains publishable text only: no scores, notes, or commentary.
- Gaps, caveats, and unsupported claims go in your final chat message, not the file.
- Write only the requested platform unless the user asks for several.
- If several are requested, finish and quality-check each one independently.

## Final message (keep it short)

- Output path, relative to the project root
- Unsupported claims or factual gaps, if any
- Quality checks that failed after revision, if any
