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

## Changes and upgrades

Do not introduce proxies by default. For existing upgradeable contracts, verify storage compatibility, initializer/reinitializer behavior, implementation locking, and upgrade authority. Do not reorder deployed storage to save gas. Use the applicable validation tooling and [OpenZeppelin upgrade guidance](https://docs.openzeppelin.com/upgrades-plugins/writing-upgradeable); do not bypass storage checks.

Optimize gas using measurements under the project's compiler settings. Use unchecked arithmetic only with a demonstrated bound and invariant; brevity is not a proof. Identify governance and recovery limitations for irreversible changes.

## Verification

Test unauthorized administration and legitimate permissionless access, reverts, adversarial callbacks, boundary values, rounding, and state transitions. Use fuzz/property and invariant tests for asset/accounting properties, with harnesses exposing internal behavior as needed. Use pinned-block fork tests for external integration and deterministic fakes for adversarial failures.

Make invariants operational: identify which sequences may move assets, change roles, pause, or upgrade, and compare accounting against an independent expected model where practical. Verify the harness reaches those sequences and does not discard every interesting input through assumptions. Include failed calls and adversarial actors when they affect the invariant.

Record compiler/optimizer versions, test evidence, gas changes when relevant, and security-review limitations. Passing tests is not an audit, and preparation does not authorize broadcasting deployments or upgrades.
