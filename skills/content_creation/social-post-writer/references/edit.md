# Stage 7: Edit & Review

Make the post tight, true and the user's own. Run passes in order. Final QA: [qa-checklist](../assets/qa-checklist.md).

## Pass 1: Substance

- [ ] One claim, stated or obvious
- [ ] Each main point has a specific (number, story, name, example)
- [ ] Contains something only the user could say
- [ ] Every fact is true and checkable; stats have a source the user gave
- [ ] Jacking: the user's insight is the post; the news/brand/person is evidence
- [ ] Hot take: the user holds it and can defend it in comments
- [ ] No invented specifics; all gaps marked `[ADD: ...]`

Failure here → back to Stage 2 or 3. Don't fix substance with wording.

## Pass 2: Cut and clarify

- Delete warm-up sentences at the start of the body.
- Cut hedges and filler: "I think", "just", "really", "very", "basically", "in today's world", "at the end of the day".
- One idea per paragraph; sentence count per profile §3.
- Replace abstract nouns with concrete ones.
- Read aloud: does it sound like the user talking? Restore their phrasing from the dump where it was lost.

## Pass 3: Anti-slop (AI tells)

Remove or rewrite:

| Tell | Example |
|---|---|
| Negation pivot | "It's not about X, it's about Y." |
| Announcer phrases | "Here's the thing:", "Let that sink in.", "Read that again." |
| Empty triads | "Faster, smarter, better." with nothing behind them |
| Rhetorical-question chains | "Want growth? Want clients? Want freedom?" |
| Generic closer | "The future belongs to those who…" |
| Inflated vocabulary | "delve", "unlock", "game-changer", "landscape", "tapestry", "leverage" (as filler) |
| Decoration | Emoji bullets everywhere, bold-Unicode text, excessive arrows |
| Hashtag stacks | More hashtags than profile §6 allows |
| Symmetrical everything | Every paragraph the same length and rhythm |

Then apply the platform's extra tells in profile §8 ([linkedin](platforms/linkedin.md) · [x](platforms/x.md) · [medium](platforms/medium.md)). Also applies to comments and replies the user drafts with AI.

## Pass 4: Format and platform

1. Save the final text to a file (X thread: posts separated by `---` lines; Medium: Markdown with `# Title` then the subtitle line).
2. Run the validator from this skill's directory:
   ```bash
   uv run scripts/validate_post.py --platform <linkedin|x|medium> --file <path>
   ```
   Add `--x-tier free` for a free X account. If `uv` isn't available, run the same command with `python3`. Exit code 1 = fatal (over the limit, unreplaced `[HOOK]`/`[TITLE]`); fix and rerun. `[WARN]` lines: fix, or report why they stay.
3. Then check what the script can't:
   - [ ] Hook fits the platform's hook unit (profile §4); line breaks placed deliberately
   - [ ] Hook + visual read as one unit
   - [ ] Links per profile §5; the post delivers full value without them
   - [ ] Hashtags, tags and mentions per profile §6
   - [ ] Policy items in profile §8 (e.g. Medium AI-disclosure note)
   - [ ] Remind the user to check a preview (spacing from docs/notes apps doesn't always survive)

## Critic mode (for "review my post" requests)

Don't rewrite. Act as a sceptical target reader and return:
1. Where they'd stop reading (line reference) and why
2. Vague or unsupported claims
3. Lines that sound generic or AI-written
4. Hook verdict against [hook](hook.md) §6 tests (long-form: also the §6b title tests)
5. Top 3 fixes, in priority order

## Gate G4

- **Interactive:** show the final post with a short change log; wait for approval or edits.
- **Autonomous:** deliver via [output-template](../assets/output-template.md).
