import { render, screen } from '@testing-library/react'
import { expect, it } from 'vitest'
import Home from './page'
import { Providers } from './providers'

it('offers to connect a wallet when disconnected', () => {
  render(
    <Providers>
      <Home />
    </Providers>,
  )
  expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent('__NAME__')
  expect(screen.getByRole('button', { name: /connect/i })).toBeInTheDocument()
})
