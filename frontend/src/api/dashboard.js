const API_BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

export async function getDashboard(withSuggestions = false) {
  const url = `${API_BASE}/api/dashboard${withSuggestions ? '?with_suggestions=true' : ''}`
  const res = await fetch(url)
  if (!res.ok) throw new Error('Failed to fetch dashboard')
  return res.json()
}