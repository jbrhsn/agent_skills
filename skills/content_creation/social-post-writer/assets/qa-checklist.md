# Final QA Checklist

Run before delivering. Any unchecked item is either fixed or reported in the output. Platform-specific values come from the loaded profile (`references/platforms/[platform].md`).

## Substance
- [ ] One clear claim with a real gap
- [ ] Every number, story, result and quote came from the user
- [ ] All missing material marked `[ADD: ...]`; all unsourced facts marked `[VERIFY: ...]`
- [ ] Contains something only this user could say

## Hook (or title + subtitle)
- [ ] Pulled from the body, not bolted on
- [ ] Clear, opens a gap, doesn't summarize
- [ ] Fits the platform's hook unit (profile §4)
- [ ] Long-form: title + subtitle pass the [hook](../references/hook.md) §6b tests
- [ ] Body pays off the promise

## Body
- [ ] Every paragraph (thread: every post; article: every section) serves the claim
- [ ] Paragraph length and blank lines per profile §3
- [ ] Thread: each post stands alone; 4–12 posts
- [ ] Article: `##` headings state points, not labels
- [ ] Within the length limit or target (profile §1)
- [ ] One CTA, no engagement bait

## Anti-slop
- [ ] No "it's not X, it's Y"
- [ ] No "Here's the thing", "Let that sink in", "Read that again"
- [ ] No empty triads, rhetorical-question chains, generic closers
- [ ] No inflated vocabulary or emoji decoration
- [ ] None of the platform's extra tells (profile §8)
- [ ] Sounds like the user's dump, not like a template

## Visual
- [ ] Format fits content and platform (profile §2/§7)
- [ ] Proof uses real material; no AI-generated screenshots, results or real people
- [ ] Prompt has all seven parts; in-image text ≤6 words; ratio from profile §7
- [ ] Alt text (X) or caption (Medium) written
- [ ] Main element readable at phone size

## Platform
- [ ] `uv run scripts/validate_post.py --platform <platform>` run; exit 0; warnings fixed or reported
- [ ] Hashtags, tags, mentions per profile §6
- [ ] Links per profile §5; post delivers full value without them
- [ ] Policy items per profile §8 raised with the user
- [ ] User reminded to check a platform preview
