# Social Post Writer

Turn raw ideas, rough notes, voice transcripts, or existing drafts into publish-ready posts for **LinkedIn**, **X** (single post, long post, thread, or Article), or **Medium** (long-form article) through a structured 7-stage pipeline. Each run targets one platform. Formerly `linkedin-post-writer`.

## Approach

One platform-neutral pipeline does the thinking: find the user's claim, the gap between what the reader expects and what the user claims, and the specifics that prove it. Everything that differs by platform (limits, folds, formats, hashtags, links, image sizes, policy) lives in one **platform profile** per platform, with the same ten sections in the same order. The stages cite profile sections ("profile §4") instead of hardcoding numbers, so a platform change is a one-file edit.

The skill separates writing the body from crafting the hook: the body is written first (Stage 4), and the hook (or, for long-form, the title and subtitle) is extracted from the body's strongest tension (Stage 5). This prevents clickbait that the body doesn't pay off.

The user's point of view is the core product. The agent structures, clarifies, and checks the argument, but never invents client stories, metrics, quotes, or credentials. Missing specifics are flagged as `[ADD: what's needed]` or `[VERIFY: ...]`.

The pipeline supports two execution modes:
- **Interactive Mode**: Pauses at explicit gates (G1 claim approval, G2 hook/title selection, G3 visual concept, G4 final review) to solicit user feedback before advancing.
- **Autonomous Mode**: Runs all stages end-to-end, logs inferences under an assumptions block, and applies a strict retry limit (max 1 loop back) to prevent circular reasoning.

The platform is never inferred: if the user doesn't name it, the skill asks.

## The Pipeline

| Stage | Name | Role | Primary Artifact |
|---|---|---|---|
| 0 | Platform + mode | Choose LinkedIn / X / Medium, load its profile, pick interactive or autonomous | [SKILL.md](SKILL.md) |
| 1 | Plan | Bucket (Growth, Authority, Conversion, Personal), platform format, reader, action | [plan.md](references/plan.md) |
| 2 | Draft | Group themes, extract specifics, flag missing evidence | [draft.md](references/draft.md) |
| 3 | Claim | Apply 4 tests (One-sentence, So-what, Only-I, Gap) | [claim.md](references/claim.md) |
| 4 | Structure | Branch A short-form post · B X thread · C long-form outline then sections | [structure.md](references/structure.md) |
| 5 | Hook | 3–5 hooks fitted to the platform's hook unit; title + subtitle pairs for long-form | [hook.md](references/hook.md) |
| 6 | Visual | Select format, enforce real vs AI boundaries, draft 7-part prompt, alt text or caption | [visual.md](references/visual.md) |
| 7 | Edit & QA | Anti-slop scrub, platform checks, deterministic validator | [edit.md](references/edit.md) |

## Platform Profiles

| Platform | Profile | Highlights |
|---|---|---|
| LinkedIn | [linkedin.md](references/platforms/linkedin.md) | 3,000 chars, ~140-char mobile fold, 4:5 images, PDF carousels, 0–3 hashtags |
| X | [x.md](references/platforms/x.md) | Premium assumed (25,000 chars; 280 free), weighted counting, ~280-char fold, threads split on `---`, 16:9 images + alt text, 0–2 hashtags, links in reply |
| Medium | [medium.md](references/platforms/medium.md) | 800–2,500-word articles, title ≤60 chars + subtitle, `##` sections, up to 5 tags, curation title tests, AI-writing disclosure policy |

Each profile has the same sections: 1 Specs · 2 Formats · 3 Structure overrides · 4 Hook unit · 5 CTA and links · 6 Hashtags, tags and mentions · 7 Visual specs · 8 Extra anti-slop and policy · 9 Distribution facts · 10 Validator profile. Each profile records its "Last verified" date; re-verify facts when platforms change.

## Deterministic Validation

The bundled validator (standard library only) checks length, fold preview, structure, placeholders, hashtags and AI-tell patterns for the chosen platform. Run it from the skill directory:

```bash
uv run scripts/validate_post.py --platform linkedin --file post.txt
uv run scripts/validate_post.py --platform x --file thread.txt              # Premium (default)
uv run scripts/validate_post.py --platform x --x-tier free --file thread.txt
uv run scripts/validate_post.py --platform medium --file article.md
```

Input conventions: an X thread separates posts with a line containing only `---`; a Medium article is Markdown with `# Title` first and the subtitle on the next non-empty line. Add `--json` for machine-readable output. Exit code 1 means a fatal check failed (over a length limit, or an unreplaced `[HOOK]` / `[TITLE]` / `[SUBTITLE]`); exit code 2 means invalid arguments, including a missing `--platform`.

## References and Assets

| File | Purpose |
|---|---|
| [example-walkthrough.md](references/example-walkthrough.md) | Worked trace from voice memo to a LinkedIn post, plus the X-thread and Medium-article deltas for the same claim |
| [principles.md](references/principles.md) | The gap, the five scroll-stopping emotions, attention vs expertise |
| [reach-formats.md](references/reach-formats.md) | Growth post strategies for LinkedIn and X: newsjacking, brand-jacking, name-jacking, hot takes |
| [image-prompt.md](references/image-prompt.md) | 7-part image prompt specification |
| [post-brief.md](assets/post-brief.md) | Inter-stage accumulator carrying context between stages |
| [qa-checklist.md](assets/qa-checklist.md) | Pre-delivery quality assurance checklist |
| [output-template.md](assets/output-template.md) | Final response schema |
