# article-crafter

Turns a finished source draft into a platform-native piece in the author's own voice: `linkedin_post.md`, `medium_post.md`, or `x_post.md`, written next to the draft.

## How it works

1. Finds the source draft: the file you name, otherwise `draft.md` in the project root (the Git repository root, or the working directory outside a repository). If there is none, it asks which file to use or asks you to write an initial draft. The draft is never modified.
2. Reads `voice.md` from the project root. If it is missing, it copies the template there and asks you to fill it in; if the title still says `TEMPLATE`, it asks you to finish it. It does not write until the voice profile is filled.
3. Checks that the audience and the reader's goal are known. If the request and the draft name neither a specific reader group nor what the reader should do afterwards, it asks with options: its top 3 suggestions, built only from the draft, plus "Other".
4. Runs a gap check: if the draft lacks a clear thesis, concrete specifics, or a real story or example, it asks up to 5 short questions instead of inventing content. All questions go out in one message; non-interactive runs write the audience and gap questions to `notes.md` and stop.
5. Loads only the target platform's reference, then writes using `core-principles.md`, that reference, `voice.md`, and the audience and goal.
6. Runs `quality-control.md` checks with at most two revision passes, then writes the file.

Every file the skill writes (the output, `_v2` copies, and `notes.md`) goes in the folder that holds the source draft, however deeply nested; for `posts/2026/launch/draft.md`, outputs land in `posts/2026/launch/`. `voice.md` is the one exception and always lives at the project root.

An existing output or `notes.md` file is never overwritten; a `_v2`, `_v3` copy is saved instead. The output contains publishable text only, and caveats go in the final chat message.

Scope: LinkedIn feed posts only; LinkedIn articles and newsletters are not supported yet.

On X, the default is a Premium long post; an X article or a short post (280 characters) is written only when you ask for one explicitly.

## Voice profile

`voice.md` belongs to your project, not to this skill. Keep it in the project root so it survives skill syncs, which replace the skill folder at every destination. The skill ships only the blank template at `assets/voice.template.md`.

## Files

| File | Purpose |
|---|---|
| `SKILL.md` | Agent-facing workflow and rules |
| `assets/voice.template.md` | Blank voice profile, copied to the project root when `voice.md` is missing |
| `references/core-principles.md` | Shared writing principles and the gap check |
| `references/linkedin.md`, `medium.md`, `x.md` | One profile per platform, loaded one at a time |
| `references/quality-control.md` | Pass/fail checks run before delivery |
| `references/examples.md` | Five worked runs: normal, thin draft, missing setup, X format choice, audience missing |

Maintainer evaluation fixtures live outside the skill in `evaluations/article-crafter/`.

## Example requests

> Adapt `draft.md` for LinkedIn.

> Turn `notes/launch-retro.md` into a Medium article.

> Write a short tweet from `draft.md`.
