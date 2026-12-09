import EmptyState from './EmptyState.jsx'
import MonitorCard from './MonitorCard.jsx'

export default function MonitorList({ monitors, loading, query, onAdd, onEdit, onDelete, onCheck }) {
  if (loading) return <div className="empty-panel" role="status">Загружаем мониторы…</div>
  if (monitors.length === 0) return <EmptyState searching={Boolean(query)} onAdd={onAdd} />

  return (
    <section className="monitor-grid" aria-label="Список мониторов">
      {monitors.map((monitor) => (
        <MonitorCard key={monitor.id} monitor={monitor} onEdit={onEdit} onDelete={onDelete} onCheck={onCheck} />
      ))}
    </section>
  )
}
