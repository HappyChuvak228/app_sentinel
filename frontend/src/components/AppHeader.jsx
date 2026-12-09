export default function AppHeader({ session, onLogout }) {
  return (
    <header className="topbar">
      <a className="brand" href="#top">
        <span className="brand-mark small-mark">A</span>
        <span>App<span>Monitor</span></span>
      </a>
      <div className="topbar-right">
        <span className="user-label">{session.username}</span>
        <span className="role-label">{session.role === 'super_admin' ? 'Суперадминистратор' : 'Администратор'}</span>
        <button className="button ghost small" onClick={onLogout}>Выйти</button>
      </div>
    </header>
  )
}
