import { render, screen } from '@testing-library/react'
import { expect, it } from 'vitest'
import { App } from './App.tsx'
import { Providers } from './providers.tsx'

it('offers to connect a wallet when disconnected', () => {
  render(
    <Providers>
      <App />
    </Providers>,
  )
  expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent('__NAME__')
  expect(screen.getByRole('button', { name: /connect/i })).toBeInTheDocument()
})
