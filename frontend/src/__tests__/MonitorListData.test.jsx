import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import MonitorList from '../components/MonitorList.jsx'

const monitor = {
  id: 1, name: 'Главный сайт', description: 'Проверка главной страницы',
  is_enabled: true, is_up: true, last_status_code: 200, last_checked_at: null,
}

describe('MonitorList', () => {
  it('shows monitors returned from the API', () => {
    render(
      <MonitorList monitors={[monitor]} loading={false} query="" onAdd={vi.fn()} onEdit={vi.fn()} onDelete={vi.fn()} onCheck={vi.fn()} />,
    )

    expect(screen.getByText('Главный сайт')).toBeInTheDocument()
    expect(screen.getByText('Проверка главной страницы')).toBeInTheDocument()
    expect(screen.getByText('Доступен')).toBeInTheDocument()
    expect(screen.queryByText('Пока нет мониторов')).not.toBeInTheDocument()
  })
})
