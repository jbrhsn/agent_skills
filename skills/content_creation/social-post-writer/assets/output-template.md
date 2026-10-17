# Output Template

Deliver in this order. Omit sections that don't apply (e.g. no visual).

---

**Platform:** [LinkedIn / X (Premium|Free) / Medium] · **Format:** [from profile §2]

**Assumptions** *(autonomous mode only)*
- [Each inference made in place of asking: bucket, format, reader, claim choice, hook/title choice, visual choice]

**Needs your input before posting**
- `[ADD: ...]` items, each with where it goes
- `[VERIFY: ...]` items

---

## Final post

Paste-ready, exactly as it should go into the platform:

- **LinkedIn / X single or long post:** the text with its line breaks.
- **X thread:** each post in order, separated by a line containing only `---`. Note which post carries media.
- **Medium / X Article:** Markdown, starting with `# Title`, then the subtitle line, then the body with `##` sections.

```
[Final text]
```

Validator: [one line from `scripts/validate_post.py --platform ...`: characters or words/reading time · fold preview or title/subtitle check · warnings]

## Hook alternatives

Short-form and thread:

| # | Hook | Type + format |
|---|---|---|
| 1 | | |
| 2 | | |

Long-form:

| # | Title | Subtitle |
|---|---|---|
| 1 | | |
| 2 | | |

## Visual

- **Format:** [none / single image / carousel / thread media / cover + inline images / video]
- **Concept:** [one line: what's shown and how it pairs with the hook or title]
- **Real material needed:** [if any]
- **Alt text / caption:** [X: alt text per image; Medium: caption per image, "AI-generated" if so]
- **Image prompt:**

```
[Filled prompt from image-prompt-template]
```

- **Carousel outline** *(LinkedIn carousel only)*:

| Slide | Headline | Body | Visual |
|---|---|---|---|

## Notes

- **Claim:** [one sentence] · **Gap:** expects [x] → claims [y]
- **Template:** [name] · **Bucket:** [name] · **Reader:** [one line]
- **Tags** *(Medium)*: [up to 5] · **Hashtags** *(LinkedIn/X)*: [per profile §6, or none]
- **Links:** [none / "put link in first reply" (X) / inline (Medium)]
- **Policy** *(Medium)*: [AI-disclosure reminder from profile §8]
- **Before posting:** preview on the platform; spacing pasted from docs/notes apps doesn't always survive.
