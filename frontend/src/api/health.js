const API_BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

export async function fetchHealth() {
  const res = await fetch(`${API_BASE}/api/health`)
  if (!res.ok) throw new Error(`Health check failed: ${res.status}`)
  return res.json()
}