import { useEffect } from 'react'

export default function Toast({ children, onClose }) {
  useEffect(() => {
    const timer = window.setTimeout(onClose, 3500)
    return () => window.clearTimeout(timer)
  }, [onClose])

  return <div className="toast" role="status">{children}</div>
}
