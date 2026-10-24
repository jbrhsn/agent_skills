# article-crafter

Turns a finished `draft.md` into a platform-native piece in the author's own voice: `linkedin_post.md`, `medium_post.md`, or `x_post.md`, written next to the draft.

## How it works

1. Reads `draft.md` (never modified) and `voice.md`.
2. Runs a gap check: if the draft lacks a clear thesis, concrete specifics, or a real story or example, it asks up to 5 short questions instead of inventing content (non-interactive runs write them to `notes.md` and stop).
3. Loads only the target platform's reference, then writes using `core-principles.md`, that reference, and `voice.md`.
4. Runs `quality-control.md` checks with at most two revision passes, then writes the file.

An existing output file is never overwritten; a `_v2`, `_v3` copy is saved instead. The output contains publishable text only, and caveats go in the final chat message.

## Files

| File | Purpose |
|---|---|
| `SKILL.md` | Agent-facing workflow and rules |
| `voice.md` | The author's voice profile; fill in the template or supply 2-3 writing samples |
| `references/core-principles.md` | Shared writing principles and the gap check |
| `references/linkedin.md`, `medium.md`, `x.md` | One profile per platform, loaded one at a time |
| `references/quality-control.md` | Pass/fail checks run before delivery |

## Example request

> Adapt `draft.md` for LinkedIn.
