# Solidity (Foundry)

Contents: 1 Toolchain decision · 2 Commands · 3 Layout and config · 4 Style · 5 Minimal and safe patterns · 6 Security checklist · 7 Gas · 8 Testing · 9 Deployment · 10 Upgradeability

## 1. Toolchain decision

**Foundry** (forge, cast, anvil, chisel) is the default: Rust-native and fastest, tests in Solidity, built-in fuzzing, invariant and fork testing, gas snapshots, and the de facto choice for protocol and audit work. **Hardhat 3** (ESM/TypeScript, Rust EDR runtime, Ignition deployments) is the alternative when a team wants TypeScript deploy scripts and plugins; it can run Solidity tests too. Don't start new projects on Hardhat 2 (support ends by mid-2027) or Truffle/Ganache (dead).

Compiler: only the latest Solidity release gets security fixes, so build with the latest stable (0.8.38 when this guide was updated; examples below use it). Leave `evm_version` at the compiler default unless the target chain lags (some L2s); then set it explicitly.

## 2. Commands

```bash
forge init my-protocol                    # src/ test/ script/ lib/forge-std
forge install OpenZeppelin/openzeppelin-contracts
forge build --sizes
forge test -vvv                           # -vvvv for traces
forge test --match-test test_Withdraw
forge fmt                                 # formatter (CI: forge fmt --check)
forge coverage --report summary
forge snapshot                            # gas snapshot; CI: forge snapshot --check
anvil                                     # local node
cast call <addr> "balanceOf(address)(uint256)" <who>
```

## 3. Layout and config

```
contracts/
├── foundry.toml
├── src/          # deployable contracts; src/interfaces/, src/libraries/ when needed
├── test/         # *.t.sol; test/invariant/ for invariant suites
├── script/       # *.s.sol deploy scripts
└── lib/          # git submodules (forge-std, openzeppelin-contracts)
```

`foundry.toml` essentials (scaffold template): pinned `solc_version`, optimizer on with explicit `optimizer_runs`, `fuzz.runs` raised in a `ci` profile, `[fmt]` settings, remappings for `@openzeppelin/contracts/`. Commit `foundry.lock` and submodule refs; pin dependency versions (`forge install org/repo@v5.x.y`). With `contracts/` as a subfolder of a bigger repo, run `forge init contracts --no-git` and `forge install` from inside it so submodules register in the root repo. Soldeer (`forge soldeer`) is an alternative to submodules; use one, not both.

## 4. Style (Solidity style guide + Foundry conventions)

- File order: pragma, imports (named: `import {ERC20} from "..."`), errors, events, types, constants/immutables, state, modifiers, constructor, external, public, internal, private, view/pure last within each group.
- Pragma: exact version for deployables (`pragma solidity 0.8.38;`), caret range for reusable libraries.
- Names: `PascalCase` contracts/structs/events/errors, `camelCase` functions and variables, `UPPER_SNAKE` constants and immutables, leading `_` for internal/private functions and private state.
- NatSpec (`@notice`, `@param`, `@return`) on every external/public function and event; nothing on obvious internals.
- One contract per file; file name = contract name.

## 5. Minimal and safe patterns

- **Don't write what OpenZeppelin v5 already has**: tokens (ERC20/721/1155), `Ownable2Step`, `AccessControl`, `Pausable`, `ReentrancyGuardTransient`, `SafeERC20`, `ECDSA`/`EIP712`, `MerkleProof`. Inherit/compose; don't fork.
- Custom errors (`error InsufficientBalance(uint256 available, uint256 needed);`), not revert strings. `require(cond, CustomError())` is supported.
- `constant` and `immutable` for values that don't change after deploy.
- Checks → effects → interactions in every function that calls out; add `nonReentrant` on external functions that move value.
- Pull over push for payments (users withdraw; don't loop-send).
- No unbounded loops over storage arrays in state-changing functions; paginate or use mappings.
- Emit an event for every state change off-chain systems care about.
- `msg.sender`, never `tx.origin`, for auth. Two-step ownership transfer.
- Use `SafeERC20` for arbitrary tokens; don't assume 18 decimals or standard return values.
- Keep contracts small and single-purpose; share logic via internal libraries, not deep inheritance trees.

## 6. Security checklist (before any deploy)

- [ ] Access control on every state-changing external function (who can call it?).
- [ ] Reentrancy: CEI followed; `nonReentrant` where value moves; read-only reentrancy considered for integrations.
- [ ] Oracle/price inputs: no spot prices from AMMs; staleness and bounds checks on Chainlink-style feeds.
- [ ] Arithmetic: `unchecked` blocks have a written invariant; rounding direction favors the protocol.
- [ ] External calls: return values checked; untrusted contracts can't block progress (DoS).
- [ ] Signatures: EIP-712 with nonce + deadline + chainId; no replay across chains/contracts.
- [ ] Front-running/MEV: slippage limits and deadlines on swaps; commit-reveal where needed.
- [ ] Static analysis clean: `slither .` (and/or `aderyn`); findings triaged, not ignored.
- [ ] Fuzz and invariant suites pass with high run counts; coverage of all external functions.
- [ ] Independent audit for anything holding real value.

## 7. Gas

Correctness and readability first; optimize measured paths with `forge snapshot` diffs. Free wins: `calldata` for external array/struct params, cache storage reads in memory within a function, pack small types into one slot, `immutable`/`constant`, custom errors, transient storage for locks. Avoid inline assembly unless a measured, reviewed hot path needs it.

## 8. Testing

```solidity
contract VaultTest is Test {
    Vault vault;
    address alice = makeAddr("alice");

    function setUp() public { vault = new Vault(); }

    function testFuzz_DepositThenWithdraw(uint96 amount) public {
        vm.assume(amount > 0);
        deal(alice, amount);
        vm.startPrank(alice);
        vault.deposit{value: amount}();
        vault.withdraw(amount);
        vm.stopPrank();
        assertEq(alice.balance, amount);
    }
}
```

- Names: `test_Description`, `testFuzz_Description`, `test_RevertWhen_Condition`, `invariant_Description`.
- Expect exact errors: `vm.expectRevert(abi.encodeWithSelector(Vault.Insufficient.selector, 0, 1));`.
- `bound(x, min, max)` over `vm.assume` for ranges (fewer rejected runs).
- Invariant tests with a handler contract for anything holding funds (e.g. total assets ≥ total shares value).
- Fork tests (`vm.createSelectFork(rpcUrl)`) for integrations with live protocols; RPC URL from env.

## 9. Deployment

- Deploy with `forge script script/Deploy.s.sol --rpc-url $RPC_URL --account deployer --broadcast --verify`.
- Keys in an encrypted keystore (`cast wallet import deployer --interactive`) or a hardware wallet. **Never** put raw private keys in `.env`, scripts or CI logs.
- Scripts are deterministic and idempotent; record deployed addresses (`broadcast/` artifacts) in git for production networks.
- Deploy to a testnet first; verify source on the explorer; transfer ownership to a multisig (Safe) immediately after deploy.

## 10. Upgradeability

Ask the user before making anything upgradeable; immutable contracts are simpler and safer. If required: UUPS via OpenZeppelin `contracts-upgradeable` v5, ERC-7201 namespaced storage, `_disableInitializers()` in the constructor, upgrade authority behind a multisig + timelock, and `openzeppelin-foundry-upgrades` for upgrade safety checks.
