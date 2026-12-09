import { useState } from 'react'
import * as api from './api/client.js'
import LoginPage from './pages/LoginPage.jsx'
import MonitorsPage from './pages/MonitorsPage.jsx'

export default function App() {
  const [session, setSession] = useState(() => api.getSession())

  async function handleLogin(username, password) {
    const result = await api.login(username, password)
    const next = { username: result.username || username, token: result.access_token, role: result.role }

    api.saveSession(next)
    setSession(next)
  }

  function logout() {
    api.clearSession()
    setSession(null)
  }

  return session
    ? <MonitorsPage session={session} onLogout={logout} />
    : <LoginPage onLogin={handleLogin} />
}
