# Domain planning prompts

Read only the sections relevant to the project. Apply a row when its trigger occurs; otherwise omit it. For each applicable row, record the decision and source, acceptance evidence, and any named resolver/blocked work. Existing contracts take precedence over illustrative approaches. These tables select planning decisions; they do not mandate features or authorize experiments.

For all domains, describe observed/proposed operating targets with workload, environment, measurement method, and basis. Do not substitute a numeric default for an unanswered product decision. Use project-version documentation when platform/protocol behavior affects the answer.

## Web development

| Trigger | Decision to record | Inspect / acceptance evidence | If unresolved |
|---|---|---|---|
| User/tenant-specific data or mutations | Server authorization owner, session transitions, durable state and cache ownership/isolation | Existing route/policy/cache code; direct allowed/forbidden calls and account-switch/cache checks | Block affected access/cache contract; ask policy or service owner |
| Interactive page or asynchronous action | UI state transitions, input validation, duplicate submission and stale-result handling; focus/keyboard, responsive and relevant rendering/SEO behavior | Existing journey/design system and render setup; success/error/delayed response and keyboard checks | Block only unspecified visible behavior; retain established design conventions |
| Schema/API or production behavior changes | Old/new compatibility, rollout sequence, cache invalidation, latency/availability target and observation, recovery trigger/owner | Deployment config, clients, migrations, monitoring; mixed-version rehearsal and measured workload | Block release readiness where compatibility or recovery evidence is absent |

## Data engineering

| Trigger | Decision to record | Inspect / acceptance evidence | If unresolved |
|---|---|---|---|
| Source-to-sink transformation | Grain, keys, source authority, schema owner, sensitivity/retention, consumer contract, volume/cadence/freshness | Source/sink schemas and samples; grain/key/quality checks and expected business totals | Block mapping that would guess identity, units, or retention policy |
| Incremental, late, deleted, duplicate, or concurrent input | Incremental boundary, record precedence, delete handling, delivery/deduplication guarantee, publication/checkpoint order and replay owner | Existing writer/checkpoint design; partial-write/restart, overlapping runs and late correction fixtures with reconciled state | Block writer/recovery units until ownership and replay guarantees are established |
| Backfill or schema change | Range/capacity, isolation from live runs, old/new consumer compatibility, reconciliation and quality/freshness alerts | Scheduler, schema history, consumers; repeated bounded backfill and source-to-sink totals | Block production backfill/rollout; prepare authorized read-only inventory and proposed checks |

## Web3 development

| Trigger | Decision to record | Inspect / acceptance evidence | If unresolved |
|---|---|---|---|
| Signing or asset movement | Chain/network, custody and signer roles, public versus privileged action, assets/units/rounding, invariant and replay-protection domain | Current contracts, wallet/protocol schemas and role policy; allowed/forbidden/replayed signature and invariant checks | Block transaction construction/signing assumptions; ask contract/security owner |
| UI/indexer consumes transaction status | Rejection/pending/replacement/finality behavior, canonical identity, reorg reconciliation and on/off-chain responsibility | Chain/client versions and indexing model; controlled replacement/reorg/restart scenarios and reconciled results | Block claims of finality or replay safety until the chain-specific contract is known |
| External pricing/protocol or upgrade/deployment | Oracle/slippage/MEV assumptions where exposed; storage/init compatibility, governance, recovery limits, deployment/key owner, independent-review need | Protocol docs, storage layout, configured network; pinned simulation/fork and adversarial checks plus required review | Block affected release; planning or simulations never imply authority to broadcast or move funds |

## Android and iOS

| Trigger | Decision to record | Inspect / acceptance evidence | If unresolved |
|---|---|---|---|
| New/changed mobile journey | Supported OS/devices, native/cross-platform conventions, navigation/links, accessibility, transient versus durable state | Existing app/design/target config; representative-device navigation, text scaling and focus checks | Ask only unresolved target/product choices; do not silently change the platform |
| Network, background work, permissions, or storage | Offline conflicts/retry owner, process-death restoration, permission denial/revocation, notification behavior, secure storage/backup and migration | Lifecycle/storage/network code and supported platform docs; restart/offline/denied-permission and migration checks | Block unspecified data-loss/conflict behavior; do not assume background execution guarantees |
| Backend or distributed app update | Old-app compatibility, signing/distribution config, store constraints, performance/battery targets where affected, recovery despite rollout delays | Backend contracts and release setup; mixed app/API versions and representative release-build/device measurements | Block release claim without required device/compatibility evidence; verify current platform/store rules |

## Troubleshooting and debugging

| Trigger | Decision to record | Inspect / acceptance evidence | If unresolved |
|---|---|---|---|
| Failure investigation | Symptom, expected result, impact, environment, reproduction, observations versus ranked hypotheses | Logs and reproducible input; each experiment predicts results that distinguish competing causes | Record unknown cause; request precise missing evidence instead of declaring certainty |
| Mitigation, repair, or performance experiment | Separate mitigation from causal repair; resource/effect limits, baseline workload, metrics and recovery criteria | Preserved evidence/data, authorized local fixture; original-fault regression or equivalent-workload comparison | Block unsafe/unapproved experiment; report incomplete causal/measurement evidence |

Use an experiment plan rather than a PRD when the task is diagnosis. A reproducible symptom alone does not establish its cause.

## Mixed systems

For each domain boundary, write `producer → consumer`, payload/identity/version, authorization, delivery/visibility promise, retry/deduplication owner, and failure/reconciliation path. Inspect both contracts; a local guarantee on one side does not establish the end-to-end result. Name the integration unit and a cross-boundary acceptance check; block it if either side's guarantee is unknown.

**Worked boundary:** A mobile offline queue publishes edits to an API. If both sides independently retry but no shared mutation identity or conflict contract exists, do not label duplicate/conflicting writes safe. Ask the API owner for those semantics, block queue replay design, and plan a disconnect-after-commit/reconnect check against durable state once the contract is settled. The example identifies missing decisions; it does not prescribe a universal conflict policy.

**Done when:** Applicable rows produce decisions with sources and observable checks, or named blockers. Copying this table's terminology into a risk list without settling the triggered decisions is incomplete planning.
