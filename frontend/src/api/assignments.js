const API_BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

export async function getAssignment(lessonId) {
  const res = await fetch(`${API_BASE}/api/lessons/${lessonId}/assignment`)
  if (!res.ok) {
    const err = await res.json()
    throw new Error(err.detail ?? 'Failed to fetch assignment')
  }
  return res.json()
}

export async function submitAssignment(lessonId, answer) {
  const res = await fetch(`${API_BASE}/api/lessons/${lessonId}/submit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ answer }),
  })
  if (!res.ok) {
    const err = await res.json()
    throw new Error(err.detail ?? 'Submission failed')
  }
  return res.json()
}

export async function getDueLessons() {
  const res = await fetch(`${API_BASE}/api/lessons/due`)
  if (!res.ok) throw new Error('Failed to fetch due lessons')
  return res.json()
}