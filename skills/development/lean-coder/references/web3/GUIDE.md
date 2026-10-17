# Web3 integrations

Use for wallets, RPC, submission, signing, indexing, and on-chain/off-chain workflows. Add Solidity for EVM contracts or Rust plus chain-specific official guidance for Rust programs. Do not transfer one chain's account, finality, or execution assumptions to another.

## Construct the affected lifecycle

Trace intended chain/account/action → authorization/signing → submission identity → inclusion/effects → required finality/derived state. Inspect chain/client/protocol contracts and persist the identity needed for recovery. Missing chain policy or transaction intent blocks dependent implementation; simulations do not expand authorization.

| Trigger | Required decision and implementation boundary | Completion evidence / blocker |
|---|---|---|
| Timeout, duplicate submission or restart | Resolve the existing operation using chain-specific identity and replay rules before constructing another | Controlled accepted-before-timeout/restart scenario; unknown submission outcome stays unknown |
| Replacement or changed account/network | Determine which operation actually executed and whether its effects match the intended action | Replacement receipt/effect and stale-identity checks; never equate any successful receipt with intended success |
| Indexing, reorgs or multi-read decisions | Canonical block/event identity, coherent snapshot, finality and rollback/replay policy | Reorg/reconnect fixtures reconcile derived state; absent policy blocks finality/correctness claims |

**Worked change:** An EVM UI shows success as soon as it receives a hash. Follow the existing transaction identity through pending, replacement and receipt status, then confirm the intended contract effects under the product's finality policy. Test a replacement with changed calldata as well as a reverted receipt. If finality policy is missing, ask its owner rather than choosing an arbitrary confirmation count. Keep broadcasts within explicit authorization and use isolated local/fork fixtures for checks.

## Identity and authorization

Bind requests to intended chain, account, contract/program, asset, and units. Wallet connection is not authentication. Signed challenges need domain separation, nonce, expiry, intended action, and replay protection; support the chain's verification paths, including contract wallets where applicable.

Protect private keys, seed phrases, signing services, RPC credentials, and approvals. Keep custody secrets out of clients and logs. Match transaction targets and approval amounts to user intent; simulation neither authorizes broadcast nor guarantees execution.

## Transaction lifecycle

Distinguish prepared, awaiting signature, rejected, submitted, pending, included, failed, replaced/dropped, and sufficiently finalized states as applicable. A hash is not success. Resolve ambiguous submission before resending; an RPC timeout may follow acceptance.

Coordinate nonce/sequence management under concurrency. Handle account/network switching and stale estimates. Use integer/base-unit arithmetic with explicit decimals and rounding for balances and financial calculations.

For EVM transactions, track replacement identity by chain, sender, and nonce as well as hash; the replacement may execute different calldata. Confirm receipt status and intended contract effects before reporting success; consult the installed client's replacement/receipt semantics, such as [ethers provider guidance](https://docs.ethers.org/v6/api/providers/). Other chains need their own expiry/replacement rules. Persist enough operation identity to recover after client restart rather than blindly creating another transfer.

## External state

Track chain identity, block height/hash, event identity, and finality assumptions. Detect reorgs and reconcile affected derived state with idempotent ingestion and bounded replay. Handle RPC limits, lag, pagination, reconnect gaps, and malformed responses.

When a decision uses several reads, pin a coherent block/state snapshot where the RPC supports it and record its finality. Revalidate transaction-critical assumptions before signing; a simulated state can change before inclusion. When ingesting events, retain canonical block identity and a rollback/replay policy so removed events cannot remain counted after a reorg.

Consider oracle freshness/decimals/manipulation, MEV, slippage/deadlines, fees, and external token/program semantics where relevant. A healthy RPC does not prove indexed data is current.

## Verification and release

Use deterministic local-chain tests and pinned-height fork/integration tests for external protocols. Record chain IDs, blocks, ABI/program versions, compiler settings, and addresses needed to reproduce results. Test rejection, revert, duplicate submission, replacement, stale data, and reorg recovery when relevant.

For deployment, upgrades, or fund movement, prepare reviewable targets, parameters, simulations, permissions, and recovery plans within existing authorization. Automated tests and analysis are evidence, not an independent security audit.
