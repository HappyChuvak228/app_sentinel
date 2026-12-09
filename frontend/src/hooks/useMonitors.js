import { useCallback, useEffect, useState } from 'react'
import * as api from '../api/client.js'

export function useMonitors(session) {
  const [monitors, setMonitors] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const refresh = useCallback(async (silent = false) => {
    if (!session) return
    if (!silent) setLoading(true)
    setError('')
    try {
      const result = await api.getMonitors(session.token)
      setMonitors(result)
    } catch (err) {
      setError(err.message || 'Не удалось загрузить мониторы')
    } finally {
      if (!silent) setLoading(false)
    }
  }, [session])

  useEffect(() => {
    refresh()
    const timer = window.setInterval(() => refresh(true), 30000)
    return () => window.clearInterval(timer)
  }, [refresh])

  const save = useCallback(async (data, id = null) => {
    if (id) await api.updateMonitor(session.token, id, data)
    else await api.createMonitor(session.token, data)
    await refresh()
  }, [refresh, session])

  const remove = useCallback(async (monitor) => {
    await api.deleteMonitor(session.token, monitor.id)
    await refresh()
  }, [refresh, session])

  const check = useCallback(async (monitor) => {
    const result = await api.triggerCheck(session.token, monitor.id)
    await refresh()
    return result
  }, [refresh, session])

  return { monitors, loading, error, setError, refresh, save, remove, check }
}
