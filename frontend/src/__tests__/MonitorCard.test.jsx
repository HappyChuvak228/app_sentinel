import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import MonitorCard from '../components/MonitorCard.jsx'

const monitor = {
  id: 'm-1', name: 'Главный сайт', description: 'Проверка главной страницы',
  url: 'https://example.com', method: 'GET', check_interval_seconds: 60,
  is_enabled: true, is_up: true, last_status_code: 200, last_checked_at: null,
}

describe('MonitorCard', () => {
  it('shows monitor description and status', () => {
    render(<MonitorCard monitor={monitor} onEdit={vi.fn()} onDelete={vi.fn()} onCheck={vi.fn()} />)

    expect(screen.getByText('Проверка главной страницы')).toBeInTheDocument()
    expect(screen.getByText('Доступен')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'https://example.com' })).toHaveAttribute('href', monitor.url)
  })
})
