export default function EmptyState({ searching, onAdd }) {
  return (
    <div className="empty-panel">
      <div className="empty-symbol">◌</div>
      <h3>{searching ? 'Ничего не найдено' : 'Пока нет мониторов'}</h3>
      <p>{searching ? 'Попробуй изменить запрос.' : 'Добавь первый сайт, чтобы он появился в списке.'}</p>
      {!searching && <button className="button secondary" onClick={onAdd}>Добавить монитор</button>}
    </div>
  )
}
