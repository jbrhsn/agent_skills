# Troubleshooting and debugging

Use for functional failures, incidents, flaky tests, build problems, and performance regressions. Diagnosis produces evidence; an authorized fix also changes and verifies code.

## Investigation checkpoints

1. Record expected/observed behavior and the failing input/environment. Done when a reproduction or precise missing evidence exists.
2. Name competing causes and their predicted observations. Done when the next experiment can distinguish them instead of merely reproducing the symptom.
3. Run one permitted distinguishing check within a concrete resource/time/trial budget. Done when the result is recorded, including failed setup.
4. Update the hypothesis from that result. Done when a cause is supported, a hypothesis is rejected, or missing evidence blocks the next experiment. A repeated unchanged result is not a new causal explanation.
5. Repair only when authorized, then verify original and adjacent behavior; otherwise report evidence and uncertainty.

## Worked investigation

Synthetic symptom: a save test expects exactly one stored row after a click, passes alone, and fails after another test. H1: the earlier test leaves a record; H2: the assertion races completion of the save. Preserve failing order, input and seed. Inspect fixture contents and controlled scheduling rather than increasing a timeout.

| Distinguishing experiment | Prediction | Next decision |
|---|---|---|
| Inspect/reset only the isolated test fixture, keeping the failing order and controlled schedule | H1 predicts a preexisting row and two rows after an awaited save; clean state gives zero before and one after | Record before/after counts; H2 remains possible if timing also changed |
| Hold save completion until the pending state is observed, then release it with the fixture clean | H2 predicts the assertion can read zero before completion, then one after completion | If observed, await the owning completion signal; retain a deterministic regression check rather than adding sleep |
| Neither predicted condition appears | Neither hypothesis is supported by these observations | Preserve evidence, inspect another boundary or request the missing trace; do not call either the root cause |

Worked result: suppose the controlled run records one preexisting row, then two after an awaited save; resetting only the fixture changes those counts to zero and one under the same schedule. That supports H1. The authorized correction restores fixture isolation and a check exercises the original order; it must not silently change the product's save contract. If no source/environment is available, report the missing artifact and leave the cause unresolved. These are illustrative observations, not a real test run.

## No-progress branch

After a repeated result with no new evidence, change the hypothesis, instrumentation, or experiment before another attempt. If that needs unavailable access or would exceed the stated budget, stop the affected experiment and report observations, rejected hypotheses, missing evidence and next action. Continue independent investigation. Do not guess a root cause or spend unbounded retries seeking a green run.

## Establish evidence

Capture expected versus observed behavior, a useful reproduction, environment and versions, triggering input, timestamps, and the first relevant error. Read the failing path and recent changes; do not assume the last edited line caused the failure. Distinguish application defects from configuration, permissions, dependency failures, resource exhaustion, and test harness problems.

Follow the operation across boundaries using redacted logs, traces, metrics, execution plans, crash reports, or thread dumps. Correlate by request, job, partition, transaction, or build ID. Avoid dumping entire payloads or secrets. Separate observations from hypotheses.

## Narrow the cause

Rank hypotheses by evidence and impact. Choose a check that distinguishes them: compare working/failing inputs, isolate a dependency, inspect state transitions, or bisect in an isolated checkout. Prefer a minimal failing test when practical.

Change one causal variable at a time where possible. A hypothesis needs a predicted observation and a disconfirming check. Repeatedly rerunning a flaky test or increasing timeouts without understanding the condition is not a fix. If reproduction is unavailable, state confidence and gather bounded instrumentation.

When a failure appears only in a suite or deployed build, compare execution order, parallelism, clocks, locale/timezone, environment variables, shared fixtures, and cache state with the passing run. Preserve failing seeds and inputs. Bisect only with a repeatable check that distinguishes the defect from setup failures; keep unrelated work intact.

For slowness, locate the cost before optimizing: browser render/network, API queue, DB query/lock, Spark shuffle/skew, worker backlog, RPC, or mobile main thread. Compare equivalent workloads; account for warmup, data distribution, concurrency, and noise. Inspect tail latency and resource cost as well as averages.

## Mitigate and repair

During an incident, limit impact within authorized scope while preserving evidence. Separate mitigation from cause: restart, rollback, or traffic reduction may restore service without explaining the defect. Do not replay writes, purge queues, reset checkpoints, run destructive SQL, or broadcast transactions as an unexamined diagnostic step.

Fix the owning boundary instead of suppressing symptoms. Add a regression check that catches the original failure when practical, then test adjacent behavior. For races and flaky tests, control clocks/scheduling or test the invariant; do not replace synchronization with sleeps.

Where safe and practical, run the same regression check against the original and repaired code under equivalent conditions. If several changes were needed, identify which established the causal correction. Verify an incident mitigation with the affected operational signal and observation window; successful command exit alone does not prove recovery.

Stop an experiment when it risks data, exceeds its resource budget, or stops producing new evidence. Continue independent investigation and identify missing access, data, or environment precisely.

## Report

Explain symptom → evidence → cause (or leading hypothesis) → fix or mitigation → verification. Include relevant locations, commands, measurements, and uncertainty. A timeout disappearing once does not establish causality; a local green run does not establish production recovery.
