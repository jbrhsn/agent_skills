import { ConnectWallet } from '@/features/wallet/ConnectWallet'

export default function Home() {
  return (
    <main className="mx-auto max-w-2xl p-8">
      <h1 className="text-3xl font-semibold">__NAME__</h1>
      <ConnectWallet />
    </main>
  )
}
