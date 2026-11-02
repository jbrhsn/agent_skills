# __NAME__

Smart contracts (Foundry) and, when present, a React web app (wagmi + viem) in `web/`.

## Contracts (`contracts/`)

```bash
cd contracts
forge build --sizes
forge test -vvv
forge fmt
forge coverage --report summary
forge snapshot                      # gas snapshot
anvil                               # local chain at http://127.0.0.1:8545
```

Deploy with an encrypted keystore, never a raw private key:

```bash
cast wallet import deployer --interactive
forge script script/Counter.s.sol --rpc-url $RPC_URL --account deployer --broadcast --verify
```

`src/Counter.sol` is Foundry's example: replace it with your contracts. OpenZeppelin Contracts is installed and remapped as `@openzeppelin/contracts/`.

## Web app (`web/`, if scaffolded)

```bash
cd web
cp .env.example .env
pnpm generate        # typed ABIs/hooks from ../contracts into src/generated.ts (runs forge build)
pnpm dev
pnpm test && pnpm lint && pnpm typecheck
```

Re-run `pnpm generate` after changing contracts and commit `src/generated.ts`.
