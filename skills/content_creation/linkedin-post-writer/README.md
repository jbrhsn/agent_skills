# LinkedIn Post Writer

Turn raw ideas, rough notes, voice transcripts, or existing drafts into publish-ready LinkedIn posts through a structured 7-stage pipeline.

## Approach

The skill separates writing the body from crafting the hook: the body is written first (Stage 4), and the hook is extracted directly from the body's strongest tension (Stage 5). This prevents formulaic clickbait that fails to deliver on its promise.

The user's point of view is the core product. The agent structures, clarifies, and checks the argument, but never invents client stories, metrics, quotes, or credentials. Any missing specifics are explicitly flagged as `[ADD: what's needed]` or `[VERIFY: ...]`.

The pipeline supports two execution modes:
- **Interactive Mode**: Pauses at explicit gates (G1 claim approval, G2 hook selection, G3 visual concept, G4 final review) to solicit user feedback before advancing.
- **Autonomous Mode**: Runs all stages end-to-end, logs inferences under an assumptions block, and applies a strict retry limit (max 1 loop back) to prevent circular reasoning.

## The Pipeline

| Stage | Name | Role | Primary Artifact |
|---|---|---|---|
| 1 | Plan | Establish bucket (Growth, Authority, Conversion, Personal), reader, and goal | [plan.md](references/plan.md) |
| 2 | Draft | Group themes, extract specifics, flag missing evidence | [draft.md](references/draft.md) |
| 3 | Claim | Apply 4 tests (One-sentence, So-what, Only-I, Gap) | [claim.md](references/claim.md) |
| 4 | Structure | Draft body using mobile-first templates (1–3 sentences/para) | [structure.md](references/structure.md) |
| 5 | Hook | Extract 3–5 hooks tailored to the ~140-char mobile fold | [hook.md](references/hook.md) |
| 6 | Visual | Select format, enforce real vs AI boundaries, draft 7-part prompt | [visual.md](references/visual.md) |
| 7 | Edit & QA | Anti-slop scrub, mobile fold check, character limits | [edit.md](references/edit.md) |

## Deterministic Validation

Use the bundled validator script to check character counts, verify mobile-fold cutoffs, and scan for AI tell phrases:

```bash
python3 scripts/validate_post.py --file path/to/draft.txt
```

## References and Assets

| File | Purpose |
|---|---|
| [example-walkthrough.md](references/example-walkthrough.md) | Complete worked trace from voice memo to final delivered post |
| [principles.md](references/principles.md) | The five scroll-stopping emotions, attention vs expertise, and feed mechanics |
| [reach-formats.md](references/reach-formats.md) | Growth post strategies: newsjacking, brand-jacking, name-jacking, hot takes |
| [platform-specs.md](references/platform-specs.md) | LinkedIn character limits, fold cutoffs, and image dimensions |
| [image-prompt.md](references/image-prompt.md) | 7-part image prompt specification |
| [post-brief.md](assets/post-brief.md) | Inter-stage accumulator carrying context between stages |
| [qa-checklist.md](assets/qa-checklist.md) | Pre-delivery quality assurance checklist |
| [output-template.md](assets/output-template.md) | Final response schema |

