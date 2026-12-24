# Quality Control

Run after writing, before saving. Answer each check pass/fail. No scores. Fix failures and re-check. If a check cannot pass with what the draft holds, deliver and report it in the final chat message rather than inventing material to pass it.

## Hard gates (any fail = must fix)

1. **Truth:** Every fact, number, quote, name, and experience appears in the source draft, including the answers, corrections, and research appended to it. A correction wins over the line it corrects. Research facts are credited to their source and never told as the author's own. An interview question is never a fact. Nothing invented. For a draft from idea mining, the source draft is only the text under `## Your draft`; the series name and number from its `**Series:**` line may also appear.
2. **Meaning:** The author's thesis and claims are unchanged or sharper, never stronger or weaker than the draft supports. Numbers, names, and quotes match the draft exactly.
3. **Clean output:** The file has no notes, scores, placeholders (such as `[TODO]` or `[insert example]`), or commentary. Markdown links to URLs the source draft provides are allowed. In `x_posts.md`, the post text inside the code blocks is clean in this sense, and the note block under each post is allowed but must follow the layout in `references/x.md` and contain no fact the draft does not support.

## Quality checks

4. **Shareability:** You can finish this sentence from the text alone, using only the draft's own material: "Someone would share this because ____." If not, sharpen the hook or bring a stronger specific from the draft forward. Do not ask the user at this stage; if it still fails after revision, report it.
5. **Audience fit:** You can name the one reader (role and situation) and the one person they would forward it to, and the piece serves the agreed goal. Examples, vocabulary, and depth fit that reader.
6. **Hook:** The first 1-2 lines work without any context, are a specific claim or scene (not a topic label, not a question), and are paid off in the body. The hook passes the tests in `core-principles.md` section 3, the draft holds what its category requires, and it is not a banned opening. In a series, its category differs from the two previous posts'.
7. **Promise:** The reader knows what they will gain within the opening, and gets it.
8. **Specifics:** No paragraph is made only of generic advice. The piece contains at least one concrete detail and one first-hand element (as the `core-principles.md` gap check defines it), both from the draft, and each section has a concrete example, number, or scenario. A story keeps the draft's when or where and its conflict. Features, tools, and steps lead with what they do for the reader wherever the draft states it.
9. **Structure:** One thesis. Each section serves it. No repeated points. Subheads (if any) read as a story.
10. **Tension:** Any contrarian or strong claim is backed by the draft and acknowledges its cost or the other side. No outrage or manufactured emotion. Every persuasion move (`core-principles.md` section 10) uses only what the draft holds: no deadline, count, testimonial, or baseline it lacks.
11. **Voice and author's words:** Reads like the author per `voice.md`; check its "never" list and sentence rhythm. Passes `core-principles.md` section 9: draft sentences reused wherever they already worked, every rewritten sentence has a named reason, nothing added, no punctuation the author does not use, no pattern from its AI list unless the author uses it, and no evasion trick.
12. **Platform fit:** Matches the length, format, and "Do not" list in the platform reference, and passes the checklist at the end of that file if it has one.
13. **Ending:** One clear takeaway or a real question the reader can answer from experience. Not a recap, and no bait ("comment X", "Agree?").
14. **Readability:** Short paragraphs, no sentence the reader must reread, no filler words that can be deleted.

15. **Story:** The story level still looks right now that the piece exists. For Spine or Touch, the piece passes the "Check" list in `storytelling.md`, above all the removal test. For None, no scene delays what the reader came for.
16. **Personal:** Someone who has never done this could not have written it. The hook, the main point, or the proof comes from the author's own experience or opinion, in words close to theirs. If the author skipped the interview, report it.

## X output

`x_posts.md` holds the number of posts `references/x.md` sets. Run checks 1-16 on every post; each post has its own story level, and None is common. With two or more posts, add one check across the set: no two posts share a hook type, body structure, or closer, and no two share an angle unless the draft supports only one (`references/x.md`, "Post count and angles"). Report a failure by post number.

## Report format (final chat message only)

- Failed checks, by number, with one line each
- Claims you could not verify from the draft
- Up to 3 paragraphs that are mostly new wording rather than the draft's (quote their first few words), so the author can put them in their own words before publishing
