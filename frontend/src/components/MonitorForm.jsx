import { useEffect, useState } from 'react'

const blank = {
  name: '', description: '', url: '', method: 'GET',
  expected_status: 200, check_interval_seconds: 60, is_enabled: true,
}

export default function MonitorForm({ monitor, onSave, onClose, error, saving }) {
  const [form, setForm] = useState(blank)

  useEffect(() => {
    setForm(monitor ? { ...blank, ...monitor } : blank)
  }, [monitor])

  function change(event) {
    const { name, value, checked, type } = event.target
    setForm((current) => ({ ...current, [name]: type === 'checkbox' ? checked : value }))
  }

  function submit(event) {
    event.preventDefault()
    onSave({
      ...form,
      description: form.description.trim(),
      expected_status: Number(form.expected_status),
      check_interval_seconds: Number(form.check_interval_seconds),
    })
  }

  return (
    <div className="modal-backdrop" onMouseDown={(event) => event.target === event.currentTarget && onClose()}>
      <section className="modal" role="dialog" aria-modal="true" aria-labelledby="monitor-form-title">
        <div className="modal-heading">
          <div><p className="eyebrow">МОНИТОР</p><h2 id="monitor-form-title">{monitor ? 'Изменить монитор' : 'Новый монитор'}</h2></div>
          <button className="icon-button" onClick={onClose} aria-label="Закрыть">×</button>
        </div>
        <form onSubmit={submit} className="monitor-form">
          <label>Название<input name="name" value={form.name} onChange={change} placeholder="Например, Основной сайт" required maxLength={255} /></label>
          <label>Адрес сайта<input name="url" type="url" value={form.url} onChange={change} placeholder="https://example.com" required /></label>
          <label>Описание<textarea name="description" value={form.description || ''} onChange={change} rows={3} maxLength={1000} placeholder="Что проверяет этот монитор?" /></label>
          <div className="form-row">
            <label>Метод<select name="method" value={form.method} onChange={change}><option>GET</option><option>HEAD</option><option>POST</option></select></label>
            <label>Интервал, сек<input name="check_interval_seconds" type="number" min="10" max="86400" value={form.check_interval_seconds} onChange={change} required /></label>
          </div>
          <label className="checkbox-label"><input name="is_enabled" type="checkbox" checked={Boolean(form.is_enabled)} onChange={change} /> Монитор активен</label>
          {error && <div className="notice error">{error}</div>}
          <div className="modal-actions"><button type="button" className="button secondary" onClick={onClose}>Отмена</button><button className="button primary" disabled={saving}>{saving ? 'Сохраняем…' : 'Сохранить'}</button></div>
        </form>
      </section>
    </div>
  )
}
