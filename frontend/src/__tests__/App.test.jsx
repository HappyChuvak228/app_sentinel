import { render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it } from 'vitest'
import App from '../App.jsx'

describe('App', () => {
  beforeEach(() => localStorage.clear())

  it('requires backend login and does not offer a demo bypass', async () => {
    localStorage.setItem('appmonitor.session', JSON.stringify({ username: 'Демо-режим', demo: true }))
    render(<App />)

    expect(screen.getByRole('button', { name: 'Войти' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Открыть демо' })).not.toBeInTheDocument()
    expect(screen.getByText('Войди в систему мониторинга.')).toBeInTheDocument()
    expect(localStorage.getItem('appmonitor.session')).toBeNull()
  })
})
