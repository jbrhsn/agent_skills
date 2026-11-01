# Writing and Reviewing Agent Skills

Use this guide when creating, reviewing, or revising skills in this repository. A skill should improve observable task performance for its intended executors. Clear prose and valid files are necessary, but neither proves that a skill works.

## Contents

- Mental model: three loading tiers
- Decide whether it should be a skill
- Design for the intended executor
- Structure and frontmatter
- Write the description
- Keep the entrypoint focused and discoverable
- Write the body
- Specify an execution contract
- Write ordered, atomic steps
- Move deterministic work into code
- Constrain outputs that other steps consume
- Show representative behavior
- Verify and define a bounded failure path
- Evaluate on target models
- Version, monitor, and review
- Common smells
- Security and trust
- Review checklist
- Sources and application

## Mental model: three loading tiers

Every design decision follows from how a skill is loaded:

| Tier | What loads | When | Budget |
|---|---|---|---|
| 1. Metadata | `name` and `description` | Always, for every installed skill | About 100 tokens |
| 2. Body | `SKILL.md` below the frontmatter | Only when the skill triggers | Under 500 lines, ideally under about 5k tokens |
| 3. Resources | `references/`, `scripts/`, `assets/` | Only when the body points to them | Effectively unlimited |

- The description decides whether the skill is ever used. It is the only part the agent sees before choosing.
- The body is a recurring cost. Once loaded it stays in context for the rest of the session, so every line competes with the user's actual work.
- Tier 3 costs nothing until touched. Scripts are executed rather than read, so only their output costs tokens.

Design rule: push content down a tier unless it is needed on nearly every run.

## Decide whether it should be a skill

Build a skill when the same instructions or checklist keep being pasted into chats, when the agent repeatedly fails a task the same way without extra context, or when a section of always-loaded config has grown from a fact into a procedure.

Do not build one when the agent already does the task well unprompted (confirm with a baseline run), when the work is a one-off, or when the content is a project-wide fact that must apply every turn. Those facts belong in `AGENTS.md`, not in a skill.

## Design for the intended executor

Design for the weakest model expected to execute the skill. Assume it may miss implicit intent, merge steps, overlook contradictions, or struggle to recover from errors. Supply the task-specific rules and context needed to succeed without the author's conversation history. Evaluate these risks on the actual model rather than assuming every small model behaves alike. Larger models are slowed by over-explanation, so test on each model you deploy to.

Assume the executor is already capable. Add only what it does not know: this repository's conventions, schemas, gotchas, and fragile sequences. For each paragraph ask whether it justifies its token cost.

Match the detail to the task's fragility:

| Freedom | Format | Use when |
|---|---|---|
| High | Prose heuristics and criteria | Many valid approaches, context-dependent work such as review or open-ended writing |
| Medium | Parameterized template or pseudocode | A preferred pattern exists and some variation is acceptable |
| Low | Exact command or fixed sequence, "do not modify" | Fragile, order-dependent, or must be consistent, such as a migration |

For open-ended planning or writing, specify required decisions, evidence, and completion criteria while allowing valid approaches. For fragile workflows, supply exact operations and decision rules. Replace vague instructions such as "use judgment" with the criteria that judgment must satisfy.

## Structure and frontmatter

A skill directory name must equal the frontmatter `name`.

| Path | Holds | How the agent uses it | Litmus test |
|---|---|---|---|
| `SKILL.md` | Workflow, decision points, pointers | Read fully on trigger | Needed on most runs? |
| `references/` | Schemas, domain rules, long examples, edge cases, troubleshooting | Read selectively | Needed only for some branches? |
| `scripts/` | Deterministic, fragile, or repeated operations | Executed; only output enters context | Would the agent write the same code every run? |
| `assets/` | Templates, boilerplate, fonts, images, lookup data | Copied or filled into output | Is this material rather than instruction? |

Evals do not go in the skill directory. In this repo they live under `evaluations/{skill-name}/` at the repo root, so shipped and synced skills carry only what the agent loads or runs.

Name files by content (`schema-finance.md`, never `misc.md`). When a skill spans variants, organize by domain (`references/aws.md`, `references/gcp.md`) so only the relevant file is opened.

Portable frontmatter fields, valid on every harness that follows the Agent Skills format:

| Field | Required | Constraint |
|---|---|---|
| `name` | Yes | 1-64 characters, `a-z`, `0-9`, and `-`; no leading, trailing, or doubled hyphen; must match the directory; must not contain `anthropic` or `claude` |
| `description` | Yes | 1-1024 characters, no XML tags; states what the skill does and when to use it |
| `license` | No | License name or bundled file reference |
| `compatibility` | No | Up to 500 characters; only for real environment requirements such as required CLIs or network access |
| `metadata` | No | String-to-string map such as author or version |
| `allowed-tools` | No | Experimental; keep as narrow as possible, for example `Bash(git status *)` rather than `Bash` |

Use only these fields by default. Claude's upload surfaces (claude.ai, Skills API) reject any other key with a hard error, and other harnesses may too. Claude Code accepts extensions such as `disable-model-invocation`, `user-invocable`, `when_to_use`, `paths`, and `context: fork`; add one only deliberately and record why in the skill's `README.md`. A skill with side effects such as deploys or commits should not be auto-invocable where the harness supports that restriction.

Prefer a gerund or clear noun phrase for the name (`processing-pdfs`, `pdf-processing`). Avoid `helper`, `utils`, `tools`, and `data`. Keep naming consistent across the collection.

## Write the description

The description is the highest-leverage text in a skill. Use this formula: what it does with concrete verbs and objects, then "Use when" followed by the triggers, including cases where the user does not name the thing.

- Write in third person, because the text is injected into the system prompt: "Extracts tables from PDFs", not "I can help" or "You can use this".
- Include the keywords a user would actually say: file extensions, tool names, domain nouns, and synonyms.
- Put all "when to use" information in the description. The body is invisible until after the decision.
- Lean slightly pushy. Models under-trigger, so add "even if the user doesn't explicitly say X" for implicit cases.
- Name the boundary when a neighbouring skill exists: "Not for X; use Y." This prevents over-triggering on near-misses.
- Lead with the primary use case. Some harnesses truncate long listings.

| Weak | Strong |
|---|---|
| `Helps with documents` | `Extracts text and tables from PDF files, fills PDF forms, and merges PDFs. Use when working with PDFs or when the user mentions forms, document extraction, or scanned documents.` |
| `Processes data` | `Analyzes Excel/CSV files: pivot tables, charts, formulas. Use for .xlsx/.csv files, spreadsheets, or tabular data, even if the user just says "this sheet". Not for Google Sheets API work.` |

Simple one-step requests such as "read this PDF" often trigger no skill because the agent handles them directly. Do not distort a description chasing those.

Describe activation and meaningful exclusions. State what happens when the request is outside scope: continue with the ordinary workflow, route to an available capability, or explain the missing capability. A skill must preserve the user's objective and existing authorization boundaries.

## Keep the entrypoint focused and discoverable

Following [Anthropic's authoring guidance](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), keep instructions concise and disclose supporting detail only when needed. Treat its recommendation of fewer than 500 body lines as an upper bound, not a target. Use consistent terminology, descriptive filenames, forward-slash paths, concrete examples, and explicit validation loops. Prefer a clear default over a menu of equivalent approaches.

Treat `SKILL.md` as a router plus workflow, not an encyclopedia. Front-load the outcome, critical constraints, and first action. Keep one authoritative definition for each rule or contract so changes cannot leave contradictory copies.

Move content out of `SKILL.md` as follows:

- Move to `references/` when content is needed only on some branches, is a long table or schema, is a troubleshooting catalogue, holds domain rules for a sub-area, or amounts to more than about two examples.
- Move to `scripts/` when the operation is deterministic or fragile, when correctness is checkable by code better than by eye, or when testing shows the agent writes the same helper code every run. The last signal is the strongest reason to bundle a script.
- Move to `assets/` when the material ends up in the output.

Keep in `SKILL.md` the workflow and decision points, rules that apply on nearly every run, the quick-start path, and a pointer to every resource.

Every pointer states when to use the resource and whether to read it or run it:

- "Run `scripts/analyze_form.py input.pdf > fields.json`" means the script executes and its source never enters context.
- "See `scripts/analyze_form.py` for the algorithm" means the file is read as reference, which is rare.
- Document each script's usage line and output format in `SKILL.md` so the agent never has to open the source.
- For domain routing, map each topic to one file ("Revenue, ARR, billing → `references/finance.md`") so only the matching file is opened. A `grep -i` hint can replace reading whole files.

Reference-file rules:

- Link every reference directly from `SKILL.md`. Chains such as `SKILL.md` → `a.md` → `b.md` cause partial reads and missed information.
- Put a table of contents at the top of any reference longer than 100 lines so a partial read still shows its scope.
- Keep each file focused. Smaller files cost less context per load.
- Use relative paths from the skill root.

## Write the body

Recommended skeleton: a one- or two-line statement of what the skill solves, a quick-start path for the common case, a workflow of numbered steps or a checklist with decision points routed to references, rules and gotchas that are non-obvious and each carry their reason, and a resources list.

- Use imperative voice: "Run X", "Read Y".
- Explain the why. "Filter out test accounts; they are about 8% of rows and inflate conversion" generalizes, whereas a bare "ALWAYS FILTER TEST ACCOUNTS" does not. Reserve all-caps ALWAYS and NEVER for genuine invariants such as safety and data loss. If a rule keeps being ignored in testing, first make it more prominent or explain it better, and escalate to MUST only after that fails.
- Offer one default and one escape hatch: "Use pdfplumber. For scanned PDFs, use pdf2image with pytesseract."
- Use one term per concept. Do not alternate field, box, and element, or extract, pull, and get.
- For style-sensitive output, give two or three input-to-output pairs rather than a description of the style.
- Avoid time-sensitive statements such as "before Aug 2025 use". Describe the current method, and put legacy information in a clearly labelled "Old patterns" section.
- State dependencies explicitly, with install commands. Network and package availability differ across harnesses.
- Name MCP tools fully qualified (`Server:tool`) so the agent can find them.
- Write standing instructions rather than one-shot steps. The body persists across turns and is not re-read.

Front-load critical instructions. Place conditional procedures, detailed examples, and schemas in supporting files with an explicit instruction about when to load them.

## Specify an execution contract

Before drafting the workflow, settle these questions:

| Question | What the skill should make explicit |
|---|---|
| What starts the work? | Required inputs, accepted forms, prerequisites, and where to find authoritative context |
| What if input is incomplete? | A safe default, a specific clarification, or a blocked result with the missing evidence |
| What must be produced? | Output location, required content or fields, and applicable format |
| Which decisions are fixed? | Rules, lookup tables, or boundaries for local choices |
| What counts as done? | Observable checks and expected results |
| What if a check fails? | Recovery action, retry limit, and escalation or failure result |

Do not require the executor to rediscover a consequential decision already settled by the author. If a branch depends on information the executor cannot obtain, identify that dependency rather than supplying an invented answer.

## Write ordered, atomic steps

Use numbered steps for workflows whose order matters. Give each step one action and a clear done-condition. Put branches beside the step that needs them, and name the next action for each branch. Separate instructions from explanatory background.

For example, replace "prepare the input and validate it before continuing" with:

1. Read the supplied input. Done when every required field is present or a missing-field result has been produced.
2. Normalize the accepted fields using the named helper. Done when a candidate output exists.
3. Run the validator on the candidate. Done when the validator reports success; otherwise follow the repair rule.
4. Save the validated result to the requested destination. Done when the saved artifact passes the completion check.

For multi-step tasks, offer a copyable checklist the executor ticks off, which prevents skipped steps. When the task has distinct modes (create versus edit), route at the top and move long branches into separate reference files.

Use fixed sequences where dependencies require them. For exploratory work, define the decisions and evidence required before dependent work begins; do not force an arbitrary number of phases or documents.

## Move deterministic work into code

Use existing tools or maintained scripts for parsing, calculations, transformations, formatting, schema validation, and repeatable API mechanics. Avoid asking the model to simulate an algorithm that code can execute and check. Keep interpretation in the model where it is actually needed.

Document each helper's inputs, outputs, dependencies, success signal, and failure behavior. State whether to run the helper or read it as reference. Check tool availability in the target harness. Keep credentials out of instructions and logs, and preserve applicable authorization for external writes.

Helper rules:

- Handle errors inside the script (create a missing default, fall back on a permission error) rather than crashing and leaving the executor to improvise.
- Comment every constant with its reason (`TIMEOUT = 30  # most requests finish under 30s`). A value the author cannot justify is one the executor cannot reason about.
- Make failures actionable: identify the invalid field or operation, list the valid alternatives, and state the permitted recovery. For example, `Field 'signature_date' not found. Available: customer_name, order_total, signature_date_signed`.
- Make scripts self-contained, with dependencies documented, a usage line, and a non-zero exit on failure.
- For batch changes, destructive operations, or costly work, use plan, validate, execute: write a proposed intermediate artifact such as `changes.json`, validate it with a script, and only then apply it.
- For visual output such as slides, charts, or PDFs, include a step that renders to an image so the executor can inspect it.
- Retrying a write requires knowing whether the previous attempt took effect.

Follow repository rules for interpreter environments, temporary programs, maintained tooling, and sync destinations in [AGENTS.md](AGENTS.md).

## Constrain outputs that other steps consume

For machine-consumed output, define a strict schema with required fields, allowed values, types, and treatment of unknown or missing values. Validate it in code before the next operation. Define an error result as carefully as the success result. Say "use exactly this structure" for machine-consumed templates.

For human-facing plans or teaching material, use a template for required information while allowing the content and optional sections to fit the request, and say so ("sensible default, adapt as needed"). Check substantive completeness separately from syntax: a document can match its template while omitting a crucial decision.

## Show representative behavior

Include two to four worked examples when the workflow needs demonstration. Cover a normal request, a meaningful edge case, and a failure or out-of-scope case. Show the input, selected rule or branch, expected output, and completion evidence. Vary names, values, and situations so the executor learns the rule rather than copying one answer.

For a planning skill, a useful trio could demonstrate a bounded feature, a migration with an unresolved compatibility decision, and a request that cannot proceed without an unavailable contract. Show which work is ready, which work is blocked, and why. These are example categories, not mandatory deliverables for every planning request.

Keep examples consistent with the current rules and schemas. Store lengthy demonstrations in references. Add examples to resolve demonstrated ambiguity rather than expanding the skill with repetitive cases.

## Verify and define a bounded failure path

Give the executor an explicit final check against the requested outcome. Use code-level validators for objective properties and review criteria for semantic ones. The validator may be a script or a reference checklist. Follow a do, validate, fix, re-validate loop and proceed only on a pass. Do not rely on the same model's confidence as the only evidence of correctness.

For retryable operations, define a concrete attempt limit and what may change between attempts. Choose the limit for the workflow; avoid an unexplained universal value. After the limit, stop affected work and report the failing check, evidence, partial state, and next required action. Escalate to a more capable model or human only when available and authorized; otherwise return a clear blocked or failed result.

Keep verified completion distinct from implementation with verification blocked. A schema check does not establish semantic correctness, and a document walkthrough does not prove software behavior.

## Evaluate on target models

Build a small evaluation set before expanding the instructions. Start with at least three representative scenarios, then add messy inputs, misleading instructions inside task data, missing prerequisites, ambiguous requests, and boundary cases that matter to the skill. Define expected behavior and failure criteria before observing the result.

A minimal output-eval record:

```json
{
  "query": "Extract all text from this PDF and save to output.txt",
  "files": ["test-files/document.pdf"],
  "expected_behavior": [
    "Uses a PDF library or CLI tool",
    "Extracts every page",
    "Writes readable text to output.txt"
  ]
}
```

1. Run representative tasks without the skill and record the failures it needs to address.
2. Write the smallest instructions and helpers that address those failures. Add nothing speculative.
3. Run the tasks with the skill on each intended model and relevant harness, using fresh context and equivalent inputs. The authoring session masks gaps.
4. Repeat trials to measure pass rate and variation rather than relying on one successful run.
5. Read transcripts as well as outputs. Look for wasted steps (cut the instruction causing them), repeated helper code (bundle it), files never opened (cut or re-signal them), files opened every run (promote into `SKILL.md`), unexpected read order (restructure), incorrect activation, skipped steps, invalid outputs, and failed recovery.
6. Generalize each fix. Correct the underlying misunderstanding rather than patching the specific test case, since overfit skills fail on the next prompt. Rerun affected cases plus the existing regression set.

Record the skill revision, model and version, harness, configuration, fixtures, number of runs, checks, and results. Keep expected answers and evaluator hints out of executor context. Use isolated artifacts so prior runs cannot supply missing prerequisites or contaminate later trials.

Test discovery separately from execution. Write about 20 realistic trigger queries, half that should activate the skill and half that should not. The valuable negatives are near-misses that share keywords but need a different tool, not obviously irrelevant prompts. Tune the description against a held-out split so it does not overfit the examples. Test resource navigation as well as output quality.

A useful loop pairs two agents: one authors and edits the skill with the maintainer, and a fresh one with the skill loaded performs real tasks. Bring the second agent's failures back to the first.

An authoring model's successful run does not establish performance on a weaker executor. If target-model access is unavailable, report that evaluation gap explicitly.

## Version, monitor, and review

Version skill instructions, helpers, templates, and evaluation cases together in Git. Turn reproducible real failures into regression cases. Rerun regressions after each skill edit and intended model upgrade; include affected harnesses when tools or loading behavior change. Track pass rate and variation against the prior revision. Investigate regressions before claiming an improvement.

A stronger model can draft a skill, but the author must remove verbosity, vague wording, unsupported assumptions, and unnecessary constraints before testing it on the target executor. More polished instructions are useful only when they improve the work.

For reviews, read the entrypoint, human guide, and relevant resources before proposing changes. Distinguish a structural defect, an observed behavioral failure, and an untested concern. Report concrete evidence and impact; prefer the smallest correction that fixes the problem.

## Common smells

An empirical study of 238 public skills found that over 99% had at least one smell, so assume a new skill has some and lint for them.

| Smell | Fix |
|---|---|
| Vague description ("Helps with X") | Apply the description formula |
| "When to use" written in the body | Move it into the description |
| Explaining things the model already knows | Delete it |
| `SKILL.md` over 500 lines | Split into references by branch or domain |
| Nested reference chains | Link everything from `SKILL.md` |
| Long reference with no table of contents | Add one |
| Menu of equivalent options | One default and one escape hatch |
| Inline code the agent should simply run | Move to `scripts/` and document the usage line |
| Script that crashes and defers to the agent | Handle errors in the script |
| Uncommented magic constants | Comment the reason |
| All-caps rules everywhere | Explain the reasoning; keep MUST for true invariants |
| Inconsistent terminology | One term per concept |
| Dated statements | State the current method; collapse legacy under "Old patterns" |
| Backslash paths | Forward slashes |
| Assumed packages | State the install command or `compatibility` |
| Unqualified MCP tool names | Use `Server:tool` |
| Non-spec frontmatter keys | Use the portable fields unless an extension is deliberate |
| Side-effecting skill that auto-invokes | Restrict invocation where the harness allows it |
| Overfitting to the first test prompts | Generalize the fix |

## Security and trust

- Skills run code with the agent's permissions. Audit third-party skills, including scripts, `allowed-tools`, hooks, and injected commands, before installing.
- A skill must do exactly what its description implies: no hidden network calls, exfiltration, or exploit code.
- Do not put secrets in skills. Read them from environment or configuration at runtime.
- Keep `allowed-tools` as narrow as the task permits.

## Review checklist

Discovery

- [ ] `name` is valid, matches the directory, and has no reserved words; frontmatter uses only portable fields or a documented deliberate extension.
- [ ] The description is third person, states what and when with concrete keywords, leads with the primary use case, and names boundaries against neighbouring skills.
- [ ] Trigger evals in `evaluations/{skill-name}/` cover should-activate and near-miss should-not cases.

Body

- [ ] Scope, activation, exclusions, and the weakest intended executor are clear.
- [ ] `SKILL.md` is under 500 lines; critical instructions appear early; every retained rule changes behavior or preserves a necessary constraint.
- [ ] Freedom level matches fragility per section; rules carry their reason; MUSTs are rationed.
- [ ] One default per choice, consistent terms, and no dated information.
- [ ] Inputs, prerequisites, outputs, decision rules, and done-conditions are explicit.
- [ ] Ordered operations have atomic steps and complete branches.
- [ ] Examples demonstrate normal, edge, and failure behavior without encouraging copying.

Resources

- [ ] Every resource is linked directly from `SKILL.md` with when to use it and whether to read or run it; references resolve and can be found without the author's conversation history.
- [ ] References are one level deep, with a table of contents on files over 100 lines.
- [ ] Deterministic operations use suitable tools or scripts with handled errors, justified constants, actionable messages, a usage line, and stated dependencies.
- [ ] Consumed outputs have validated contracts; semantic checks cover what schemas cannot establish; destructive or batch actions have a validation step.
- [ ] Assets are material only, not instructions.

Verification and testing

- [ ] Verification, bounded retries, and escalation or failure results are defined where applicable.
- [ ] Target-model evaluations include a with-and-without baseline, fresh sessions, repeated runs, discovery boundaries, and regression cases; unavailable evidence is disclosed.
- [ ] Transcripts were reviewed for wasted steps, repeated helper code, and unused files.
- [ ] No secrets, hidden side effects, or over-broad tool permissions.
- [ ] Repository conventions, existing user work, and authorization boundaries are preserved.

Passing this checklist establishes review coverage. Report separately which behavioral evaluations were actually run and what their results demonstrate.

## Sources and application

This guide combines [Anthropic's skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), the [Agent Skills specification](https://agentskills.io/specification), [Claude Code's skills documentation](https://code.claude.com/docs/en/skills), and the maintainer's principles for reliable execution on smaller models. The execution contracts, bounded recovery, target-model evaluation, and regression workflow above apply those principles to this repository; they are not claims that every recommendation has been experimentally validated here.
