# Interface and interaction specification

Use existing interface docs or an appropriately named document such as `docs/uiux.md`. Choose applicable parts of [the template](../assets/uiux.template.md); a mixed system may need both UI and service contracts.

Describe what consumers can observe and rely on. Include diagrams, wireframes, schemas, or concrete examples when they remove ambiguity. Respect existing design systems and user choices rather than inventing visual constraints.

## Construct one operation

1. Identify its consumer, entry condition, state owner, and requirement. Done when authority and the source of truth are named.
2. Define accepted input and observable success. Done when validation, output, durable effects, and visibility timing are explicit.
3. Trace the operation's boundaries. Done when relevant invalid input, forbidden actor, interruption, duplicate/concurrent attempt, and changed session/resource conditions have a defined result or named blocker. Omit a condition only when the operation cannot encounter it or an existing contract already covers it.
4. Define recovery for each failure row. Done when the next permitted action and possible committed effects are known. A missing response is not evidence of a failed write; use an established replay guarantee or reconciliation contract. If neither establishes safe recovery, block the retry design pending evidence.
5. Link each important result to an owner and acceptance check. Done when UI and service units consume the same contract and do not independently invent failure semantics.

## Worked visual operation

Synthetic example: renaming a saved list. The server owns the stored name; the UI owns the draft. Existing policy permits only the list owner. The established response contract returns the authoritative saved name on success; no automatic mutation retry is assumed.

| State / condition | Visible behavior and effects | Action / next state | Evidence to plan |
|---|---|---|---|
| Owner opens rename | Current name in a labeled field; focus moves into it; stored value unchanged | Edit or cancel; cancel restores focus to the launching control | Keyboard open/cancel and focus assertions |
| Empty submitted name | Validation message associated with the field; no request | Edit; focus remains at the invalid field | Assert message and absence of mutation |
| Valid save pending | Save disabled; draft retained; stored name not represented as updated yet | Wait; prevent duplicate submission | Controlled delayed response and submission count |
| Success response | Display authoritative name; close editor; restore focus | Normal list view | Assert displayed value and persisted state at the service boundary |
| Permission failure | Keep stored value unchanged; explain permission loss | Close or regain access according to existing session policy | Direct forbidden mutation and UI recovery |
| Response lost; commit unknown | Preserve draft; do not claim success or failure of storage | Reconcile using the established status/read contract before offering a safe retry; a stale or still-in-flight read is insufficient. Missing reconciliation blocks this branch's design | Commit-before-response-loss fixture and recovery check |

## Worked headless operation

Synthetic batch import: the service owner has confirmed `batch_id` replay identity, atomic publication, and conflict detection when the same ID carries different content. These are explicit example contracts, not guarantees to assume for another service. Define the actual wire schema/error envelope from project evidence.

| Input / condition | Observable result and committed effects | Recovery / acceptance |
|---|---|---|
| Valid unseen batch | Validated rows published once; result identifies the batch and published count | Compare business keys/counts/totals with input |
| Invalid row | Validation result locates the row; atomic contract means no rows published | Correct input; assert sink unchanged |
| Same ID and same content replayed | Existing result returned; no additional publication | Replay after response loss; assert one durable effect |
| Same ID with changed content | Conflict result; original publication unchanged | Resolve identity/content with owner; do not silently overwrite |
| Consumer lacks import authority | Existing authorization error; no publication or sensitive result | Test direct denied call and unchanged sink |

For a service without confirmed publication/replay semantics, record the missing contract and block the affected mapping/retry unit. A schema example alone does not settle these guarantees.

## Visual interfaces

Describe primary journeys, screen/navigation structure, important components, state ownership, and transitions. For affected operations, cover meaningful loading, empty, error, success, disabled, retry, cancellation, and stale-data behavior; do not invent states merely to fill a table.

Specify validation feedback, focus movement, keyboard/screen-reader access, text scaling, responsive layouts, and permission-dependent behavior. Include account/session changes, offline recovery, interrupted operations, and destructive-action confirmation when relevant.

Stable screen/component/flow IDs help larger plans trace behavior to implementation. Small features can refer to named sections. Background requirements need no artificial screen.

## Conversational and command interfaces

Define invocation, inputs/defaults, output formats, error/exit semantics, session persistence, cancellation, and non-interactive behavior. Include representative successful and recovery flows. Example wording can be illustrative unless exact output is a compatibility contract.

## APIs, events, data jobs, and libraries

Identify caller, authentication/authorization, inputs and outputs, validation, errors, side effects, timeouts, retries, idempotency, ordering, pagination, and compatibility where applicable. Define partial-success behavior and visibility of intermediate state.

Use schemas and examples where precision matters. For data work include grain, keys, freshness, replay, and schema evolution; for Web3 include chain identity, finality, and index reconciliation. Keep implementation choices distinct from public contracts.

## Consistency

Map important interactions to requirements and implementation ownership. Check recovery paths and externally visible states, not only successful flows. Track assumptions/open decisions without forcing another approval stage; document depth follows complexity, not a page cap.

**Done when:** Every affected operation has input, success/effects, relevant failure/recovery rows, state ownership, and an acceptance owner, or explicit blockers for the missing decisions. For CLI/chat operations, include actual output/exit examples and cancellation/non-interactive behavior instead of inventing visual states.
