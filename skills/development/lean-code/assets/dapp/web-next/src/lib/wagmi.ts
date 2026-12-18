import { createConfig, http } from 'wagmi'
import { foundry, sepolia } from 'wagmi/chains'
import { injected } from 'wagmi/connectors'

/** Chains, wallets and RPC transports. `foundry` is the local anvil chain (31337). */
export const config = createConfig({
  chains: [foundry, sepolia],
  connectors: [injected()],
  ssr: true,
  transports: {
    [foundry.id]: http(),
    [sepolia.id]: http(process.env.NEXT_PUBLIC_SEPOLIA_RPC_URL),
  },
})

declare module 'wagmi' {
  interface Register {
    config: typeof config
  }
}
