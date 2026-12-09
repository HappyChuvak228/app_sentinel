import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import MonitorList from '../components/MonitorList.jsx'

describe('MonitorList', () => {
  it('shows an empty state and the add action when there are no monitors', () => {
    const onAdd = vi.fn()
    render(<MonitorList monitors={[]} loading={false} query="" onAdd={onAdd} onEdit={vi.fn()} onDelete={vi.fn()} onCheck={vi.fn()} />)

    expect(screen.getByText('Пока нет мониторов')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Добавить монитор' })).toBeInTheDocument()
  })
})
