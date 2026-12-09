import { useState } from 'react'

export default function Login({ onLogin }) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function submit(event) {
    event.preventDefault()
    setLoading(true)
    setError('')
    try {
      await onLogin(username.trim(), password)
    } catch (err) {
      setError(err.message || 'Не удалось войти')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="login-screen">
      <section className="login-panel">
        <div className="brand-mark">A</div>
        <p className="eyebrow">WEB APPLICATION MONITORING</p>
        <h1>AppMonitor</h1>
        <p className="muted">Войди в систему мониторинга.</p>
        <form onSubmit={submit} className="login-form">
          <label>Логин<input value={username} onChange={(e) => setUsername(e.target.value)} autoComplete="username" required /></label>
          <label>Пароль<input type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" required /></label>
          {error && <div className="notice error">{error}</div>}
          <button className="button primary full" disabled={loading}>{loading ? 'Входим…' : 'Войти'}</button>
        </form>
      </section>
    </main>
  )
}
