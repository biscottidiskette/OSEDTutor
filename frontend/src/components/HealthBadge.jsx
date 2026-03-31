import { useEffect, useState } from 'react'
import { fetchHealth } from '../api/health'

export default function HealthBadge() {
  const [health, setHealth] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchHealth()
      .then(setHealth)
      .catch(err => setError(err.message))
  }, [])

  if (error) {
    return (
      <div style={styles.badge('#c0392b')}>
        API offline — {error}
      </div>
    )
  }

  if (!health) {
    return <div style={styles.badge('#888')}>Connecting to API...</div>
  }

  return (
    <div style={styles.badge('#27ae60')}>
      API {health.status} — v{health.version} [{health.environment}]
    </div>
  )
}

const styles = {
  badge: (color) => ({
    display: 'inline-block',
    padding: '4px 12px',
    borderRadius: '4px',
    fontSize: '12px',
    fontFamily: 'monospace',
    color: '#fff',
    backgroundColor: color,
  })
}