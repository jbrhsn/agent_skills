# Learn by building

Use when the user requests learning alongside the project. Build a curriculum from the actual implementation units and the learner's starting knowledge; avoid teaching every possible prerequisite before useful work begins.

Use [topics](../assets/topics.template.md) and [learning plan](../assets/learning-plan.template.md) as optional starting points. Small projects can combine them.

## Build an assessed learning unit

1. Select the next implementation outcome and its authoritative acceptance checks. Done when the learning activity enables an actual build unit.
2. Identify the concept needed for the next decision and the learner's prerequisite evidence. Done when known knowledge is distinguished from an assumption; if unknown, use one short diagnostic exercise.
3. Define a practice task with observable success criteria. Done when copying the demonstrated solution alone cannot satisfy the understanding check; vary input, ask for a prediction, or diagnose a fault.
4. Specify what to do if the check fails. Done when the misconception has a focused explanation/example and a different retry task; repeated difficulty changes the lesson or requests help rather than falsely marking mastery.

## Worked topic and unit

Synthetic example: U-03 imports events under a confirmed batch-replay contract. Topic L-02 is replay identity and durable effects. Prerequisite: the learner can read a batch payload and explain a persisted key. Ask them to trace two identical deliveries; if they cannot distinguish delivery attempts from business records, first trace a three-row example together.

**Practice:** Using the build's authorized local fixture, deliver a batch twice and compare source/sink business keys and totals. Predict the result before running; explain what changes if the same identity carries different content. Link U-03's acceptance check rather than copying its test inventory. If local execution is unavailable, use an explicitly labeled paper trace; do not claim it verifies the implementation.

**Understanding criteria:** The learner distinguishes attempt identity from durable effects, explains the owning contract's behavior for identical versus changed content, and proposes an interruption point that tests recovery. A passing tool run without that explanation establishes software evidence only, not conceptual understanding.

**Likely misconception and response:** “A success response means a retry can never duplicate data.” Show the confirmed contract's commit-before-response-loss case, then ask for a new trace using a different batch. If the second trace still misses the distinction, record the topic as needing support, reduce the example, and ask what part is unclear. Do not block unrelated authorized build work or withhold requested code as punishment.

**Failure/out-of-scope branch:** If the service's replay contract is unknown, teach the distinction between assumed and established guarantees and block dependent implementation per the plan. Learning mode cannot turn a guessed contract into a fact. If the user requested implementation without teaching, omit this curriculum.

Introduce concepts close to first use while allowing earlier foundations when later work depends on them. Cover the relevant mix of language/framework, interface/contracts, testing/debugging, security, and operations. Explain what each concept enables in this project.

For each unit, link needed topics, explain the approach and likely traps, and identify how the learner can demonstrate understanding and verify behavior. Use hints, examples, or code to the degree requested; do not assume that withholding code or forcing a separate build session improves learning.

Link the plan's authoritative acceptance checks instead of copying them by default. If copied for standalone exercises, preserve IDs and update both copies when behavior changes.

Use relevant official documentation matching the project version and verify links when browsing is available. Prefer a few useful resources over a source quota; annotate why a resource is useful when helpful. Mark unverified links or unavailable evidence honestly. Adjust depth from feedback and observed difficulties.

**Done when:** Each selected topic names the build outcome it enables, prerequisite evidence, practice, understanding criteria, and a response to difficulty. Keep software acceptance and learning assessment separate and report both honestly.
