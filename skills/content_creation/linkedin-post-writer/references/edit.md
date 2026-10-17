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
- One idea per paragraph; 1–3 sentences each.
- Replace abstract nouns with concrete ones.
- Read aloud: does it sound like the user talking? Restore their phrasing from the dump where it was lost.

## Pass 3: Anti-slop (AI tells)

Remove or rewrite:

| Tell | Example |
|---|---|
| Negation pivot | "It's not about X, it's about Y." (LinkedIn named this pattern for demotion) |
| Announcer phrases | "Here's the thing:", "Let that sink in.", "Read that again." |
| Empty triads | "Faster, smarter, better." with nothing behind them |
| Rhetorical-question chains | "Want growth? Want clients? Want freedom?" |
| Generic closer | "The future belongs to those who…" |
| Inflated vocabulary | "delve", "unlock", "game-changer", "landscape", "tapestry", "leverage" (as filler) |
| Decoration | Emoji bullets everywhere, bold-Unicode text, excessive arrows |
| Hashtag stacks | More than 3 hashtags |
| Symmetrical everything | Every paragraph the same length and rhythm |

Also applies to comments the user drafts with AI.

## Pass 4: Format and mobile

- [ ] Run `python3 scripts/validate_post.py` to deterministically verify characters, mobile fold cut, and anti-slop patterns
- [ ] Hook fits the mobile fold; line breaks placed deliberately
- [ ] Hook + visual read as one unit
- [ ] Blank lines between paragraphs
- [ ] Under 3,000 characters
- [ ] 0–3 hashtags, or none
- [ ] Links: only if essential; post delivers full value without them
- [ ] Tags: only people genuinely relevant and likely to respond
- [ ] Remind the user to check a preview (spacing from docs/notes apps doesn't always survive)

## Critic mode (for "review my post" requests)

Don't rewrite. Act as a sceptical target reader and return:
1. Where they'd stop reading (line reference) and why
2. Vague or unsupported claims
3. Lines that sound generic or AI-written
4. Hook verdict against [hook](hook.md) §6 tests
5. Top 3 fixes, in priority order

## Gate G4

- **Interactive:** show the final post with a short change log; wait for approval or edits.
- **Autonomous:** deliver via [output-template](../assets/output-template.md).
