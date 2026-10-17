# Stage 2: Draft (organize raw material)

Turn the user's raw input (idea, brain dump, voice transcript, notes, old draft) into organized material. This stage **organizes**; it does not write the post or add ideas.

## If the user has only an idea

Prompt them to dump material. Ask for:
1. What happened / what they noticed (a story or situation)
2. What they believe about it that others in their field don't
3. Specifics: numbers, names, before/after, a mistake they made
4. Who it matters to and why

Suggest 15 minutes of unedited writing or a voice memo. Don't let them polish.

## Organize the material

1. **Group** content into themes. Keep the user's wording.
2. **Extract specifics** into a list: every number, named example, story, quote, result.
3. **Extract beliefs:** every opinion or claim the user makes.
4. **Flag vagueness:** general statements with no specific behind them. For each, ask (interactive) or mark `[ADD: example / number / story for "..."]` (autonomous).
5. **Flag unverifiable facts:** stats without sources, claims about third parties. Mark `[VERIFY: ...]`.

## Rules

- Never fill a vague point with an invented example, number or anecdote.
- Never add opinions the user didn't express.
- Discard nothing yet; Stage 3 decides what survives.

## Output (into post-brief)

```
THEMES: ...
SPECIFICS: ...
BELIEFS: ...
GAPS: [ADD: ...] / [VERIFY: ...]
```

## Gate

At least one specific exists. If none, stop and ask the user, in either mode.
