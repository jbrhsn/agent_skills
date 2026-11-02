'use client'

import { useConnect, useConnection, useConnectors, useDisconnect } from 'wagmi'

export function ConnectWallet() {
  const { address, isConnected } = useConnection()
  const connectors = useConnectors()
  const connect = useConnect()
  const disconnect = useDisconnect()

  if (isConnected) {
    return (
      <div className="mt-4 flex items-center gap-4">
        <code>{address}</code>
        <button type="button" className="rounded border px-3 py-1" onClick={() => disconnect.mutate()}>
          Disconnect
        </button>
      </div>
    )
  }

  return (
    <div className="mt-4 flex flex-col gap-2">
      {connectors.map((connector) => (
        <button
          key={connector.uid}
          type="button"
          className="rounded border px-3 py-1"
          disabled={connect.isPending}
          onClick={() => connect.mutate({ connector })}
        >
          Connect {connector.name}
        </button>
      ))}
      {connect.error && (
        <p role="alert" className="text-red-600">
          {connect.error.message}
        </p>
      )}
    </div>
  )
}
