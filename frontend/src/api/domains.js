const API_BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

export async function getDomains() {
  const res = await fetch(`${API_BASE}/api/domains`)
  if (!res.ok) throw new Error('Failed to fetch domains')
  return res.json()
}

export async function createDomain(data) {
  const res = await fetch(`${API_BASE}/api/domains`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })
  if (!res.ok) {
    const err = await res.json()
    throw new Error(err.detail ?? 'Failed to create domain')
  }
  return res.json()
}

export async function updateDomain(id, data) {
  const res = await fetch(`${API_BASE}/api/domains/${id}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })
  if (!res.ok) throw new Error('Failed to update domain')
  return res.json()
}

export async function deleteDomain(id) {
  const res = await fetch(`${API_BASE}/api/domains/${id}`, { method: 'DELETE' })
  if (!res.ok) throw new Error('Failed to delete domain')
  return res.json()
}