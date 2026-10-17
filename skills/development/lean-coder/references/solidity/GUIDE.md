# Solidity and EVM contracts

Start with assets at risk, invariants, roles, compiler/EVM target, deployed storage, and external protocol assumptions. Use maintained, version-compatible libraries for established standards; library reuse does not prove the integration safe. Read [Web3](../web3/GUIDE.md) for signing and transaction lifecycle.

## Security and semantics

### Worked corrections

| Trigger | Incorrect approach | Correction criteria | Discriminating check |
|---|---|---|---|
| Deposit token can charge a transfer fee | Credit the requested amount unconditionally | Follow the protocol's supported-asset/accounting contract; observed receipt may differ from requested amount | Adversarial token fixture charges a fee; compare credited shares/liabilities and actual balances against an independent expected model |
| One recipient can revert during payout | Assume a loop always reaches later recipients | Establish required payment semantics, then isolate failure using the existing approved pattern; do not silently redesign payouts | Reverting recipient plus legitimate recipient; assert the intended progress and replay/reentrancy invariants |
| Invariant fuzzing reports success | Reject all interesting sequences with assumptions | Verify actors/actions reach asset, role and failure transitions under the harness | Inspect exercised sequences and compare accounting after both successful and reverted actions; an unreachable invariant is not evidence |

Differentiate permissionless entry points from privileged administration. Enforce the intended authorization and accounting on each operation; do not add owner-only restrictions to public token transfers or deposits.

Analyze reentrancy across functions/contracts, including callbacks and observable intermediate state. Apply checks-effects-interactions and suitable guards where they uphold the invariant. Validate external-call results and account for token behavior such as missing return values, transfer fees, rebasing, and callbacks.

For signatures, check domain/chain binding, nonces, expiry, and replay. Never use tx.origin for authorization. Consider oracle freshness, decimals, bounds, manipulation, rounding direction, slippage, and transaction ordering where relevant.

Bound user-driven loops and gas growth. Preserve events needed for accounting, governance, debugging, and indexing even when no current consumer is known.

For balance/share conversions, specify units, rounding direction, zero-supply behavior, and who benefits from rounding. Test tiny amounts and repeated operations as well as large values. If supporting fee-on-transfer or rebasing assets, account for observed balance changes according to the protocol contract; safe token-call wrappers alone do not establish correct accounting.

Do not use `private` storage to hold a secret; on-chain data remains observable. For refunds or payouts, determine whether one recipient's revert can block unrelated users. Prefer an established pull/claim mechanism when it fits the contract, with replay and reentrancy protection; do not silently change payment semantics. Check the compiler-matched [Solidity security guidance](https://docs.soliditylang.org/en/latest/security-considerations.html).

## Encoding, arithmetic, and authority decisions

Use the pinned compiler/EVM and installed library major version. Linked latest/5.x references explain mechanisms; choose matching documentation before copying APIs. Existing digest formats, supported signer types, accounting/reset semantics and governance are compatibility contracts, not local refactoring choices.

| Trigger | Implementation decision | Discriminating check |
|---|---|---|
| Authorization/commitment digest combines dynamic values | Use unambiguous typed encoding or the protocol's established format. Hashing cannot repair ambiguous packed input; do not ban intentional standardized packed formats or silently change an existing digest. See [packed ABI encoding](https://docs.soliditylang.org/en/latest/abi-spec.html#non-standard-packed-mode). | Distinct application inputs such as `("a", "bc")` and `("ab", "c")` must not produce the same commitment under the selected contract; include compatibility vectors. |
| Supported signers include contract wallets | Use the installed ERC-1271-aware verification path rather than ECDSA recovery alone; verify validity at the defined consumption point because contract approval can change. Do not silently widen an EOA-only protocol. See [SignatureChecker](https://docs.openzeppelin.com/contracts/5.x/api/utils/cryptography). | Valid EOA/contract signer, rejected signature, and revoked contract approval before use; rejection preserves the contract's nonce/asset invariants. |
| Administrative roles or ownership change | Map operation → required role → role admin, including grant/revoke/upgrade/recovery authority. Preserve approved governance; in a two-step handoff, nomination is not acceptance. Do not introduce timelocks or renounce roles as incidental cleanup. See [access-control administration](https://docs.openzeppelin.com/contracts/5.x/access-control). | Unauthorized grant, revoked actor, pending/accepted transfer and completed handoff: intended new authority works, former authority no longer does where the policy requires revocation. |
| Reset/reuse of storage containing a mapping | `delete`/`pop` of containing records does not clear nested mapping entries. Define reset semantics and use the established generation, tracked-key cleanup or non-reused identity design within gas bounds; never introduce unbounded clearing. See [clearing mappings](https://docs.soliditylang.org/en/latest/security-considerations.html#clearing-mappings). | Write, remove/reset, recreate the same slot, then read: old allowances/votes/balances cannot reactivate unless intentionally retained by contract. |
| Multiply then divide large integers | Prove the intermediate product fits or use a compatible full-precision helper such as the installed `mulDiv` with explicit economic rounding. Dividing first can lose precision; a helper still has denominator/final-result limits. See [OpenZeppelin Math](https://docs.openzeppelin.com/contracts/5.x/api/utils#Math). | Tiny values, zero denominator, final overflow, and a product exceeding uint256 whose quotient fits; compare with an independent exact-integer model and the declared rounding. |

**Worked encoding repair:** Two adjacent dynamic strings can share packed bytes even when their tuple differs. First establish the protocol's typed digest/domain and compatibility requirements; then encode without that ambiguity and test both tuple splits plus existing valid signatures. Changing an authorization digest may invalidate existing approvals, so it requires an explicit migration/compatibility decision rather than a cosmetic hash replacement.

## Changes and upgrades

Do not introduce proxies by default. For existing upgradeable contracts, verify storage compatibility, initializer/reinitializer behavior, implementation locking, and upgrade authority. Do not reorder deployed storage to save gas. Use the applicable validation tooling and [OpenZeppelin upgrade guidance](https://docs.openzeppelin.com/upgrades-plugins/writing-upgradeable); do not bypass storage checks.

Optimize gas using measurements under the project's compiler settings. Use unchecked arithmetic only with a demonstrated bound and invariant; brevity is not a proof. Identify governance and recovery limitations for irreversible changes.

When compiler, optimizer, IR pipeline or EVM target changes, inspect applicable [compiler known bugs](https://docs.soliditylang.org/en/latest/bugs.html) against the exact version and settings. Reproduce builds with the pinned configuration and supported chain/fork, then review changed bytecode, gas-sensitive behavior, existing tests and deployed storage compatibility where affected. Do not upgrade to the newest compiler or change settings simply to silence an unexplained warning; record which bug conditions apply and what evidence permits the change.

## Verification

Test unauthorized administration and legitimate permissionless access, reverts, adversarial callbacks, boundary values, rounding, and state transitions. Use fuzz/property and invariant tests for asset/accounting properties, with harnesses exposing internal behavior as needed. Use pinned-block fork tests for external integration and deterministic fakes for adversarial failures.

Make invariants operational: identify which sequences may move assets, change roles, pause, or upgrade, and compare accounting against an independent expected model where practical. Verify the harness reaches those sequences and does not discard every interesting input through assumptions. Include failed calls and adversarial actors when they affect the invariant.

Record compiler/optimizer versions, test evidence, gas changes when relevant, and security-review limitations. Passing tests is not an audit, and preparation does not authorize broadcasting deployments or upgrades.
