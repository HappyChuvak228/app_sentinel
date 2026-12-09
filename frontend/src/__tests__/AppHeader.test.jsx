import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import AppHeader from '../components/AppHeader.jsx'

describe('AppHeader', () => {
  it('identifies a super administrator after login', () => {
    render(<AppHeader session={{ username: 'superadmin', role: 'super_admin' }} onLogout={vi.fn()} />)

    expect(screen.getByText('superadmin')).toBeInTheDocument()
    expect(screen.getByText('Суперадминистратор')).toBeInTheDocument()
  })
})
