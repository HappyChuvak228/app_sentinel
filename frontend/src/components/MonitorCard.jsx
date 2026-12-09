function statusOf(monitor) {
  if (!monitor.is_enabled) return { label: 'Отключён', tone: 'neutral' }
  if (monitor.is_up === true) return { label: 'Доступен', tone: 'good' }
  if (monitor.is_up === false) return { label: 'Недоступен', tone: 'bad' }
  return { label: 'Ожидает проверки', tone: 'pending' }
}

export default function MonitorCard({ monitor, onEdit, onDelete, onCheck }) {
  const status = statusOf(monitor)
  const checkedAt = monitor.last_checked_at
    ? new Date(monitor.last_checked_at).toLocaleString('ru-RU')
    : 'Ещё не проверялся'

  return (
    <article className="monitor-card">
      <div className="card-topline"><span className="monitor-icon">↗</span><span className={`status-pill ${status.tone}`}><i />{status.label}</span></div>
      <h3>{monitor.name}</h3>
      <a className="monitor-url" href={monitor.url} target="_blank" rel="noreferrer">{monitor.url}</a>
      <p className="description">{monitor.description?.trim() || 'Описание пока не добавлено.'}</p>
      <div className="card-metrics"><div><span>Метод</span><strong>{monitor.method || 'GET'}</strong></div><div><span>Интервал</span><strong>{monitor.check_interval_seconds || 60} сек</strong></div><div><span>Код ответа</span><strong>{monitor.last_status_code ?? '—'}</strong></div><div><span>Последняя проверка</span><strong>{checkedAt}</strong></div></div>
      <div className="card-actions"><button className="button secondary small" onClick={() => onCheck(monitor)}>Проверить</button><button className="button ghost small" onClick={() => onEdit(monitor)}>Изменить</button><button className="button ghost small danger-text" onClick={() => onDelete(monitor)}>Удалить</button></div>
    </article>
  )
}
