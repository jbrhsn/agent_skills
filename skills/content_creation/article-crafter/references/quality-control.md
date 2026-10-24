# Quality Control

Run after writing, before saving. Answer each check pass/fail. No scores. Fix failures, re-check, maximum 2 revision passes. If a check still fails, deliver and report it in the final chat message.

## Hard gates (any fail = must fix)

1. **Truth:** Every fact, number, quote, name, and experience appears in the source draft or was given by the user in answers. Nothing invented.
2. **Meaning:** The author's thesis and claims are unchanged or sharper, never stronger than the draft supports.
3. **Clean output:** The file has no notes, scores, placeholders (such as `[TODO]` or `[insert example]`), or commentary. Markdown links to URLs the source draft provides are allowed.

## Quality checks

4. **Shareability:** You can finish this sentence from the text alone, using only the draft's own material: "Someone would share this because ____." If not, sharpen the hook or bring a stronger specific from the draft forward. Do not ask the user at this stage; if it still fails after revision, report it.
5. **Hook:** The first 1-2 lines work without any context, are specific, and are paid off in the body.
6. **Promise:** The reader knows what they will gain within the opening, and gets it.
7. **Specifics:** No paragraph is made only of generic advice. Each section has a concrete example, number, or scenario from the draft.
8. **Structure:** One thesis. Each section serves it. No repeated points. Subheads (if any) read as a story.
9. **Voice:** Reads like the author per `voice.md`. Check against its "never" list and sentence rhythm. No stock AI phrasing ("delve", "game-changer", "unlock", "In conclusion", "It's not X, it's Y" patterns used repeatedly).
10. **Platform fit:** Matches the length, format, and "Do not" list in the platform reference.
11. **Ending:** One clear takeaway or real question. Not a recap.
12. **Readability:** Short paragraphs, no sentence the reader must reread, no filler words that can be deleted.

## Report format (final chat message only)

- Failed checks, by number, with one line each
- Claims you could not verify from the draft
