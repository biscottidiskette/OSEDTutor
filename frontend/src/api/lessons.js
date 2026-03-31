const API_BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

export async function getLessons(domainId) {
  const res = await fetch(`${API_BASE}/api/domains/${domainId}/lessons`)
  if (!res.ok) throw new Error('Failed to fetch lessons')
  return res.json()
}

export async function getLesson(lessonId) {
  const res = await fetch(`${API_BASE}/api/lessons/${lessonId}`)
  if (!res.ok) throw new Error('Failed to fetch lesson')
  return res.json()
}

export async function generateLesson(lessonId, forceRegenerate = false) {
  const res = await fetch(`${API_BASE}/api/lessons/${lessonId}/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ force_regenerate: forceRegenerate }),
  })
  if (!res.ok) throw new Error('Failed to generate lesson')
  // Returns a ReadableStream for streaming
  return res.body.getReader()
}