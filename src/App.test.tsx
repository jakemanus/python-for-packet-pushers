import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import App from './App'

describe('App shell', () => {
  it('shows the app name', () => {
    render(<App />)
    expect(screen.getByRole('heading', { name: /python for packet pushers/i })).toBeInTheDocument()
  })

  it('offers a way to start learning', () => {
    render(<App />)
    expect(screen.getByRole('button', { name: /start lesson 1/i })).toBeInTheDocument()
  })
})
