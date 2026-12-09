const API = '/api'
const SESSION_KEY = 'appmonitor.session'

export function getSession() {
  try {
    const session = JSON.parse(localStorage.getItem(SESSION_KEY) || 'null')
    if (!session?.token) {
      localStorage.removeItem(SESSION_KEY)
      return null
    }
    return session
  } catch {
    return null
  }
}

export function saveSession(session) {
  localStorage.setItem(SESSION_KEY, JSON.stringify(session))
}

export function clearSession() {
  localStorage.removeItem(SESSION_KEY)
}

async function request(path, { token, ...options } = {}) {
  const headers = new Headers(options.headers || {})
  if (token) headers.set('Authorization', `Bearer ${token}`)
  if (options.body && !(options.body instanceof FormData)) {
    headers.set('Content-Type', 'application/json')
  }

  const response = await fetch(`${API}${path}`, { ...options, headers })
  const text = await response.text()
  let data = null
  if (text) {
    try { data = JSON.parse(text) } catch { data = text }
  }

  if (!response.ok) {
    const detail = data?.detail
    const message = Array.isArray(detail)
      ? detail.map((item) => item.msg || 'Ошибка проверки данных').join('; ')
      : detail || `Ошибка запроса (${response.status})`
    throw new Error(message)
  }
  return data
}

export async function login(username, password) {
  const form = new FormData()
  form.set('username', username)
  form.set('password', password)
  return request('/auth/login', { method: 'POST', body: form })
}

export const getMonitors = (token) => request('/monitors/', { token })
export const createMonitor = (token, monitor) => request('/monitors/', {
  method: 'POST', token, body: JSON.stringify(monitor),
})
export const updateMonitor = (token, id, monitor) => request(`/monitors/${id}`, {
  method: 'PUT', token, body: JSON.stringify(monitor),
})
export const deleteMonitor = (token, id) => request(`/monitors/${id}`, {
  method: 'DELETE', token,
})
export const triggerCheck = (token, id) => request(`/monitors/${id}/check`, {
  method: 'POST', token,
})
