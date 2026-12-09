import { useMemo, useState } from 'react'
import AppHeader from '../components/AppHeader.jsx'
import MonitorForm from '../components/MonitorForm.jsx'
import MonitorList from '../components/MonitorList.jsx'
import MonitorSearch from '../components/MonitorSearch.jsx'
import StatCard from '../components/StatCard.jsx'
import Toast from '../components/Toast.jsx'
import { useMonitors } from '../hooks/useMonitors.js'

export default function MonitorsPage({ session, onLogout }) {
  const { monitors, loading, error, setError, save, remove, check } = useMonitors(session)
  const [notice, setNotice] = useState('')
  const [query, setQuery] = useState('')
  const [editing, setEditing] = useState(null)
  const [formOpen, setFormOpen] = useState(false)
  const [saving, setSaving] = useState(false)
  const [formError, setFormError] = useState('')

  const filtered = useMemo(() => {
    const text = query.trim().toLowerCase()
    if (!text) return monitors
    return monitors.filter((monitor) => `${monitor.name} ${monitor.url} ${monitor.description || ''}`.toLowerCase().includes(text))
  }, [monitors, query])

  const stats = {
    total: monitors.length,
    online: monitors.filter((monitor) => monitor.is_enabled && monitor.is_up === true).length,
    down: monitors.filter((monitor) => monitor.is_enabled && monitor.is_up === false).length,
  }

  function openForm(monitor = null) {
    setEditing(monitor)
    setFormError('')
    setFormOpen(true)
  }

  async function submitMonitor(data) {
    setSaving(true)
    setFormError('')
    try {
      await save(data, editing?.id || null)
      setFormOpen(false)
      setEditing(null)
      setNotice(editing ? 'Изменения сохранены' : 'Монитор добавлен')
    } catch (err) {
      setFormError(err.message || 'Не удалось сохранить монитор')
    } finally {
      setSaving(false)
    }
  }

  async function deleteMonitor(monitor) {
    if (!window.confirm(`Удалить монитор «${monitor.name}»?`)) return
    try {
      await remove(monitor)
      setNotice('Монитор удалён')
    } catch (err) { setError(err.message || 'Не удалось удалить монитор') }
  }

  async function checkMonitor(monitor) {
    try {
      await check(monitor)
      setNotice('Проверка завершена')
    } catch (err) { setError(err.message || 'Не удалось проверить монитор') }
  }

  return (
    <div className="app-shell">
      <AppHeader session={session} onLogout={onLogout} />
      <main className="content" id="top">
        <section className="page-heading">
          <div><p className="eyebrow">ОБЗОР СИСТЕМЫ</p><h1>Мониторинг сервисов</h1><p className="muted">Следи за доступностью веб-приложений в одном месте.</p></div>
          <button className="button primary" onClick={() => openForm()}><span>＋</span> Добавить монитор</button>
        </section>
        <section className="stats-grid" aria-label="Сводка мониторинга">
          <StatCard label="Всего мониторов" value={stats.total} icon="◉" />
          <StatCard label="Доступны" value={stats.online} icon="↗" tone="green" />
          <StatCard label="Недоступны" value={stats.down} icon="!" tone="red" />
        </section>
        <MonitorSearch value={query} onChange={setQuery} count={filtered.length} />
        {error && <div className="notice error page-notice">{error}</div>}
        <MonitorList monitors={filtered} loading={loading} query={query} onAdd={() => openForm()} onEdit={openForm} onDelete={deleteMonitor} onCheck={checkMonitor} />
      </main>
      {formOpen && <MonitorForm monitor={editing} onSave={submitMonitor} onClose={() => { setFormOpen(false); setFormError('') }} error={formError} saving={saving} />}
      {notice && <Toast onClose={() => setNotice('')}>{notice}</Toast>}
    </div>
  )
}
