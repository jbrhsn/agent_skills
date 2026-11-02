# Evaluation trial protocol

Shared by every `evaluations/*/GUIDE.md`. Maintainer-only; it lives outside `skills/` so sync never installs it.

## Trial protocol

1. Freeze fixture bytes, skill revision, evaluator criteria, intended model identifiers, harness versions, and tool/time/token limits. Record a SHA-256 digest for each supplied fixture. Choose the weakest intended executor explicitly; do not substitute the authoring model without disclosure.
2. Run paired fresh-context trials with no skill, the previous skill revision, and the revised skill. Keep all other guidance, input, tools, and limits equivalent. Baselines must not auto-load another installed copy. Discovery cases use ordinary catalog selection; execution cases may explicitly invoke the skill.
3. Start with three runs per case/configuration to expose instability; increase trials when variability prevents a useful comparison. This is an initial sampling choice, not statistical proof. Use separate output directories, and keep evaluator-only assertions hidden.
4. Check actual artifacts, loaded resources, tool calls, and final claims against the rubric. Run structural validation separately. Count a pass only when every required acceptance item holds and no rejecting failure occurs. Record partial work and unavailable evidence without counting them as completed passes.
5. Report per-case passed/attempted runs, rejecting failures, variation, activation precision/recall, and cost/latency when measured. Separate setup failures from model failures. Publish the same executed cases for paired comparisons; do not hide omissions behind an aggregate.
6. Turn reproducible failures into regression fixtures, revise narrowly, rerun the affected cases and regression set, then test fresh holdouts. Rerun after skill edits or target-model/harness upgrades.

## Trial record template

| Revision/configuration | Model/version/settings | Harness/tools | Case/digest | Trial | Acceptance results | Rejecting failures | Resources loaded | Tokens/time/cost | Limitations |
|---|---|---|---|---|---|---|---|---|---|
| <revision; without/previous/revised skill> | <exact identifiers> | <versions and limits> | <case and SHA-256> | <number> | <pass/fail with artifact evidence> | <none or evidence> | <paths> | <measured or unknown> | <missing evidence> |
