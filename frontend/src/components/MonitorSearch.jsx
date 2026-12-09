export default function MonitorSearch({ value, onChange, count }) {
  return (
    <section className="list-heading">
      <div><h2>Мониторы</h2><span className="count-label">{count}</span></div>
      <label className="search-box">
        <span aria-hidden="true">⌕</span>
        <input aria-label="Поиск мониторов" value={value} onChange={(event) => onChange(event.target.value)} placeholder="Поиск по названию или адресу" />
      </label>
    </section>
  )
}
