# Writing Skills

A skill lets a lower-end model reach a very good outcome, comparable to a highly capable model's, at less cost. It does so by giving the model what it lacks: an expert's judgment and the maintainer's opinions. Skills are written with a highly capable model so that this reasoning ends up on the page.

Name no specific AI model for running a skill: say highly capable, average, or lower-end.

**Fix the outcome, free the path.** Be definite about what the skill produces and what makes it good. Leave how to get there to the agent's reasoning, except where a step is genuinely fragile.

## Hard constraints

Everything else in this guide is a default.

- **Frontmatter:** `name` is 1-64 characters of `a-z 0-9 -`, matches the directory, and contains neither `anthropic` nor `claude`. `description` is 1-1024 characters with no XML. Use only `name`, `description`, `license`, `compatibility`, `metadata`, and `allowed-tools` unless you add an extension on purpose and note it in the skill's README. Some harnesses reject unknown keys.
- **No dependency on another skill.** Never name another skill in what the agent reads, and never use its path or files. Describe the capability instead (see "Standing alone, working together"). The one exception is a pair that shares a file, `init-session` and `end-session`.
- **Paths are relative to the skill root, with forward slashes.**
- **No secrets and no hidden side effects.** Keep `allowed-tools` narrow.
- **Downloads stay in the user's project.** Tools, packages and models a skill needs go into `assets/tools/` or `assets/models/` at the root of the user's repo, caches included, and each folder gets a `.gitignore` containing `*`. The skill tells the user the size first. Packages of a project the skill builds go where that project's package manager puts them. List every download under "External dependencies" in the skill's README and in the root README.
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

## Standing alone, working together

A skill is installed on its own as often as with the others, so it must finish its job alone. It should also make use of better help when that is there. Both work if the skill describes the help it wants and lets the agent look for it:

- **Own one area.** Two skills that both make thumbnails compete for the same request, and both get worse as each is improved separately. When areas overlap, give the area to one skill and take it out of the other in the same change. Keep only what the skill can't work without.
- **Say what is needed, not who does it.** The agent already sees the descriptions of all installed skills. A name breaks when that skill is missing, renamed or replaced by a better one.
- **Say when to look.** Name the moment in the workflow, such as "a beat needs a realistic object that simple SVG can't carry". A general "use other skills" is ignored.
- **Say what to hand over and what to take back:** subject, size, colours, format, and the path for the file.
- **Always give the way without it:** a simpler means of its own, a question to the user, or one line on what is missing.
- **Stay in scope.** Other skills are for what the user asked for or what the job needs, never for extras nobody wanted.

| Weak | Strong |
|---|---|
| Use the image-studio skill for backdrops. | When a beat needs scenery that simple SVG can't carry, check whether an available skill makes such pictures. Ask for a PNG in the frame's size, in the film's colours, saved into `assets/`. None available: simplify the picture, or search free media. |

A skill can also be the one that is called. Say in it what changes then: it takes size and style from the work that asked, delivers the file there, and goes back without offering more.

## Description

The description is the only text the agent sees when it chooses a skill. Write it in the third person: what the skill does, then "Use when…" with the words users actually say, including implicit cases. Lead with the main use. When a neighbouring skill shares keywords, add "Not for X", without naming the neighbour: the agent sees the other descriptions and finds it. When you change a description, read it beside the neighbours' descriptions.

## Files

| Path | Holds | Loaded |
|---|---|---|
| `SKILL.md` | Outcome, judgment, workflow, pointers (under about 500 lines) | On trigger |
| `flows/` | One guide per flow, for a skill that covers several jobs (`SKILL.md` then only finds the flow and holds the shared rules) | When the user's request needs that flow |
| `references/` | Branch-specific guidance, long examples, rubrics | When the body points to it |
| `scripts/` | Work code does more reliably: parsing, counting, validating, scaffolding | Run; only the output is read |
| `assets/` | Templates copied into output, finished examples that show the level | When used |

Link every reference directly from `SKILL.md`, or from the flow guide that needs it, and say when to open it. References don't send the agent on to further references it can't do without. Prefix them with their flow (`photo_light.md`), and write every path from the skill root. Long references are fine, but give them a contents list. For each script, give its usage line and its output in `SKILL.md`, and make its errors say what to do next.

## The skill's README

It is for people, and says three things: what the skill is about, how to use it, and how it works. That includes example requests, limits and external dependencies. No claims about quality, no test results, scores or evaluations, and no comparison of models. The same goes for the text in its banner and card.

## Development loop

There is no in-repo evaluation. Draft the skill with a strong model, sync it, use it on real tasks, and revise it from the feedback. Read feedback by its symptom:

| Symptom | Likely cause |
|---|---|
| Correct but generic | Missing judgment: target, opinions, or examples |
| An instruction is ignored | Buried, unexplained, or contradicted |
| Stiff or oddly literal | Too many hard rules, or a template followed rigidly |
| Stalls or asks too much | A missing default |
| Wrong skill triggers | The description |

When reviewing a skill, read its README and the resources it points to first, then ask: Is the outcome definite? Is the reasoning on the page? Is it clear which rules are firm? Is anything stale, duplicated, or contradictory? Does it work with no other skill installed, and does another skill already own part of it?

Sources: [Anthropic's skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), the [Agent Skills specification](https://agentskills.io/specification), and [Claude Code skills docs](https://code.claude.com/docs/en/skills).
