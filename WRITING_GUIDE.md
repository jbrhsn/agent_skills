# Writing and Reviewing Agent Skills

Use this guide when creating, reviewing, or revising skills in this repository. A skill should improve observable task performance for its intended executors. Clear prose and valid files are necessary, but neither proves that a skill works.

## Design for the intended executor

Design for the weakest model expected to execute the skill. Assume it may miss implicit intent, merge steps, overlook contradictions, or struggle to recover from errors. Supply the task-specific rules and context needed to succeed without the author's conversation history. Evaluate these risks on the actual model rather than assuming every small model behaves alike.

Match the detail to the task. For open-ended planning or writing, specify required decisions, evidence, and completion criteria while allowing valid approaches. For fragile workflows, supply exact operations and decision rules. Replace vague instructions such as “use judgment” with the criteria that judgment must satisfy.

## Keep the entrypoint focused and discoverable

Following [Anthropic's authoring guidance](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), keep instructions concise, make the description explain capability and activation context, and disclose supporting detail only when needed. Treat its recommendation of fewer than 500 body lines as an upper bound, not a target. Link references directly from `SKILL.md`; include contents in reference files longer than 100 lines. Use consistent terminology, descriptive filenames, forward-slash paths, concrete examples, and explicit validation loops. Prefer a clear default over a menu of equivalent approaches.

Front-load the outcome, critical constraints, and first action. Place conditional procedures, detailed examples, and schemas in supporting files with an explicit instruction about when to load them. Keep one authoritative definition for each rule or contract so changes cannot leave contradictory copies.

Describe both activation and meaningful exclusions. State what happens when the request is outside scope: continue with the appropriate ordinary workflow, route to an available capability, or explain the missing capability. A skill must preserve the user's objective and existing authorization boundaries.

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

For example, replace “prepare the input and validate it before continuing” with:

1. Read the supplied input. Done when every required field is present or a missing-field result has been produced.
2. Normalize the accepted fields using the named helper. Done when a candidate output exists.
3. Run the validator on the candidate. Done when the validator reports success; otherwise follow the repair rule.
4. Save the validated result to the requested destination. Done when the saved artifact passes the completion check.

Use fixed sequences where dependencies require them. For exploratory work, define the decisions and evidence required before dependent work begins; do not force an arbitrary number of phases or documents.

## Move deterministic work into code

Use existing tools or maintained scripts for parsing, calculations, transformations, formatting, schema validation, and repeatable API mechanics. Avoid asking the model to simulate an algorithm that code can execute and check. Keep interpretation in the model where it is actually needed.

Document each helper's inputs, outputs, dependencies, success signal, and failure behavior. State whether to run the helper or read it as reference. Check tool availability in the target harness. Keep credentials out of instructions and logs, and preserve applicable authorization for external writes.

Make failures actionable: identify the invalid field or operation and the permitted recovery. Explain configuration values that affect correctness. For batch changes or costly operations, validate a proposed intermediate artifact before applying it. Retrying a write requires knowing whether the previous attempt took effect.

Follow repository rules for interpreter environments, temporary programs, maintained tooling, and sync destinations in [AGENTS.md](AGENTS.md).

## Constrain outputs that other steps consume

For machine-consumed output, define a strict schema with required fields, allowed values, types, and treatment of unknown or missing values. Validate it in code before the next operation. Define an error result as carefully as the success result.

For human-facing plans or teaching material, use a fixed template for required information while allowing the content and optional sections to fit the request. Check substantive completeness separately from syntax: a document can match its template while omitting a crucial decision.

## Show representative behavior

Include two to four worked examples when the workflow needs demonstration. Cover a normal request, a meaningful edge case, and a failure or out-of-scope case. Show the input, selected rule or branch, expected output, and completion evidence. Vary names, values, and situations so the executor learns the rule rather than copying one answer.

For a planning skill, a useful trio could demonstrate a bounded feature, a migration with an unresolved compatibility decision, and a request that cannot proceed without an unavailable contract. Show which work is ready, which work is blocked, and why. These are example categories, not mandatory deliverables for every planning request.

Keep examples consistent with the current rules and schemas. Store lengthy demonstrations in references. Add examples to resolve demonstrated ambiguity rather than expanding the skill with repetitive cases.

## Verify and define a bounded failure path

Give the executor an explicit final check against the requested outcome. Use code-level validators for objective properties and review criteria for semantic ones. Do not rely on the same model's confidence as the only evidence of correctness.

For retryable operations, define a concrete attempt limit and what may change between attempts. Choose the limit for the workflow; avoid an unexplained universal value. After the limit, stop affected work and report the failing check, evidence, partial state, and next required action. Escalate to a more capable model or human only when available and authorized; otherwise return a clear blocked or failed result.

Keep verified completion distinct from implementation with verification blocked. A schema check does not establish semantic correctness, and a document walkthrough does not prove software behavior.

## Evaluate on target models

Build a small evaluation set before expanding the instructions. Start with at least three representative scenarios, then add messy inputs, misleading instructions inside task data, missing prerequisites, ambiguous requests, and boundary cases that matter to the skill. Define expected behavior and failure criteria before observing the result.

1. Run representative tasks without the skill and record the failures it needs to address.
2. Write the smallest instructions and helpers that address those failures.
3. Run the tasks with the skill on each intended model and relevant harness, using fresh context and equivalent inputs.
4. Repeat trials to measure pass rate and variation rather than relying on one successful run.
5. Inspect outputs and execution traces for incorrect activation, skipped steps, missed references, invalid outputs, and failed recovery.
6. Correct observed causes and rerun affected cases plus the existing regression set.

Record the skill revision, model/version, harness, configuration, fixtures, number of runs, checks, and results. Keep expected answers and evaluator hints out of executor context. Use isolated artifacts so prior runs cannot supply missing prerequisites or contaminate later trials.

Test discovery separately from execution: include requests that should activate the skill and nearby requests that should not. Test resource navigation as well as output quality. An authoring model's successful run does not establish performance on a weaker executor. If target-model access is unavailable, report that evaluation gap explicitly.

## Version, monitor, and review

Version skill instructions, helpers, templates, and evaluation cases together in Git. Turn reproducible real failures into regression cases. Rerun regressions after each skill edit and intended model upgrade; include affected harnesses when tools or loading behavior change. Track pass rate and variation against the prior revision. Investigate regressions before claiming an improvement.

A stronger model can draft a skill, but the author must remove verbosity, vague wording, unsupported assumptions, and unnecessary constraints before testing it on the target executor. More polished instructions are useful only when they improve the work.

For reviews, read the entrypoint, human guide, and relevant resources before proposing changes. Distinguish a structural defect, an observed behavioral failure, and an untested concern. Report concrete evidence and impact; prefer the smallest correction that fixes the problem.

## Review checklist

- [ ] Scope, activation, exclusions, and the weakest intended executor are clear.
- [ ] Critical instructions appear early; every retained rule changes behavior or preserves a necessary constraint.
- [ ] Inputs, prerequisites, outputs, decision rules, and done-conditions are explicit.
- [ ] Ordered operations have atomic steps and complete branches.
- [ ] Deterministic operations use suitable tools or scripts with documented failure behavior.
- [ ] Consumed outputs have validated contracts; semantic checks cover what schemas cannot establish.
- [ ] Examples demonstrate normal, edge, and failure behavior without encouraging copying.
- [ ] References resolve and can be found without the author's conversation history.
- [ ] Verification, bounded retries, and escalation or failure results are defined where applicable.
- [ ] Target-model evaluations include repeated runs, discovery boundaries, and regression cases; unavailable evidence is disclosed.
- [ ] Repository conventions, existing user work, and authorization boundaries are preserved.

Passing this checklist establishes review coverage. Report separately which behavioral evaluations were actually run and what their results demonstrate.

## Sources and application

This guide combines [Anthropic's skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) with the maintainer's principles for reliable execution on smaller models. The execution contracts, bounded recovery, target-model evaluation, and regression workflow above apply those principles to this repository; they are not claims that every recommendation has been experimentally validated here.
