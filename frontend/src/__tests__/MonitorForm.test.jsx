import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import MonitorForm from '../components/MonitorForm.jsx'

describe('MonitorForm', () => {
  it('submits the description and numeric settings', () => {
    const onSave = vi.fn()
    render(<MonitorForm monitor={null} onSave={onSave} onClose={vi.fn()} saving={false} />)

    fireEvent.change(screen.getByLabelText('Название'), { target: { value: 'Документация' } })
    fireEvent.change(screen.getByLabelText('Адрес сайта'), { target: { value: 'https://docs.example.com' } })
    fireEvent.change(screen.getByLabelText('Описание'), { target: { value: 'Публичная документация' } })
    fireEvent.click(screen.getByRole('button', { name: 'Сохранить' }))

    expect(onSave).toHaveBeenCalledWith(expect.objectContaining({
      name: 'Документация',
      url: 'https://docs.example.com',
      description: 'Публичная документация',
      expected_status: 200,
      check_interval_seconds: 60,
    }))
  })
})
