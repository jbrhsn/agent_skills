# Writing Skills

A skill lets a small model (Haiku, a small Gemini) do clearly above-average work by giving it what it lacks: an expert's judgment and the maintainer's opinions. Skills are written with a stronger model so that this reasoning ends up on the page.

**Fix the outcome, free the path.** Be definite about what the skill produces and what makes it good. Leave how to get there to the agent's reasoning, except where a step is genuinely fragile.

## Hard constraints

Everything else in this guide is a default.

- **Frontmatter:** `name` is 1-64 characters of `a-z 0-9 -`, matches the directory, and contains neither `anthropic` nor `claude`. `description` is 1-1024 characters with no XML. Use only `name`, `description`, `license`, `compatibility`, `metadata`, and `allowed-tools` unless you add an extension on purpose and note it in the skill's README. Some harnesses reject unknown keys.
- **Other skills by name, never by path.** Sync flattens the category folders away.
- **Paths are relative to the skill root, with forward slashes.**
- **No secrets and no hidden side effects.** Keep `allowed-tools` narrow.
- **Honesty:** never tell the model to invent results, sources, or the user's experiences, or to overwrite the user's work silently.

## What goes in a skill

1. **The outcome.** What gets produced, where, and what "done" means. Be definite here.
2. **What good looks like, and why.** Describe the qualities that separate excellent from adequate, with reasons. The reason is what lets the model handle cases you didn't foresee.
3. **Opinions as defaults.** State preferences plainly, each with its reason. Give one default plus an escape hatch, not a menu.
4. **Mediocre moves to avoid.** Name the generic things a model does on this task and what to do instead.
5. **Examples that show the decision.** What was noticed, what was rejected, and why. Vary the examples so the model learns the move instead of copying the answer.

Skip what the model already knows. Explain how an expert, or the maintainer, decides.

## Keep it flexible

- **Few hard rules.** Reserve MUST and NEVER for safety, data loss, honesty, and formats a tool parses. Small models follow rules literally, and stacked rules collide or make output stiff. Say outright that the rest are defaults.
- **Make taste checkable.** Yes/no questions ("Does a concrete scene open the piece?") or a weak-versus-strong contrast work better than adjectives like "engaging".
- **Add structure only where it pays.** Number the steps only when order matters. Add a completion check, retry limit, or special branch only where real use showed the model stalling or looping.
- **Exact formats only for machine-read output.** A template for human-facing output is a starting point.
- **Fix causes, not cases.** When feedback shows a failure, supply the missing reasoning or example rather than a rule aimed at that one case. Cut something whenever you add.

## Description

The description is the only text the agent sees when it chooses a skill. Write it in the third person: what the skill does, then "Use when…" with the words users actually say, including implicit cases. Lead with the main use. When a neighbouring skill shares keywords, add "Not for X; use Y." When you change a description, read it beside the neighbours' descriptions.

## Files

| Path | Holds | Loaded |
|---|---|---|
| `SKILL.md` | Outcome, judgment, workflow, pointers (under about 500 lines) | On trigger |
| `references/` | Branch-specific guidance, long examples, rubrics | When the body points to it |
| `scripts/` | Work code does more reliably: parsing, counting, validating, scaffolding | Run; only the output is read |
| `assets/` | Templates copied into output | When used |

Link every reference directly from `SKILL.md` and say when to open it. Don't chain references. Long references are fine, but give them a contents list. For each script, give its usage line and its output in `SKILL.md`, and make its errors say what to do next.

## Development loop

There is no in-repo evaluation. Draft the skill with a strong model, sync it, use it on real tasks, and revise it from the feedback. Read feedback by its symptom:

| Symptom | Likely cause |
|---|---|
| Correct but generic | Missing judgment: target, opinions, or examples |
| An instruction is ignored | Buried, unexplained, or contradicted |
| Stiff or oddly literal | Too many hard rules, or a template followed rigidly |
| Stalls or asks too much | A missing default |
| Wrong skill triggers | The description |

When reviewing a skill, read its README and the resources it points to first, then ask: Is the outcome definite? Is the reasoning on the page? Is it clear which rules are firm? Is anything stale, duplicated, or contradictory?

Sources: [Anthropic's skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), the [Agent Skills specification](https://agentskills.io/specification), and [Claude Code skills docs](https://code.claude.com/docs/en/skills).
