# Final QA Checklist

Run before delivering. Any unchecked item is either fixed or reported in the output.

## Substance
- [ ] One clear claim with a real gap
- [ ] Every number, story, result and quote came from the user
- [ ] All missing material marked `[ADD: ...]`; all unsourced facts marked `[VERIFY: ...]`
- [ ] Contains something only this user could say

## Hook
- [ ] Pulled from the body, not bolted on
- [ ] Clear, opens a gap, doesn't summarize
- [ ] Fits ~140-character mobile fold
- [ ] Body pays off the promise

## Body
- [ ] Every paragraph serves the claim
- [ ] 1–3 sentences per paragraph, blank lines between
- [ ] Under 3,000 characters
- [ ] One CTA, no engagement bait

## Anti-slop
- [ ] No "it's not X, it's Y"
- [ ] No "Here's the thing", "Let that sink in", "Read that again"
- [ ] No empty triads, rhetorical-question chains, generic closers
- [ ] No inflated vocabulary or emoji decoration
- [ ] Sounds like the user's dump, not like a template

## Visual
- [ ] Format fits content
- [ ] Proof uses real material; no AI-generated screenshots, results or real people
- [ ] Prompt has all seven parts; in-image text ≤6 words
- [ ] Main element readable at phone size

## Platform
- [ ] Deterministic checks passed via `python3 scripts/validate_post.py` (length, fold preview, slop patterns)
- [ ] 0–3 hashtags
- [ ] Post delivers full value without any link
- [ ] Tags only for relevant people
- [ ] User reminded to check a mobile preview
