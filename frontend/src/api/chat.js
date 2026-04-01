const API_BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

export async function getChatHistory(lessonId) {
  const res = await fetch(`${API_BASE}/api/lessons/${lessonId}/chat`)
  if (!res.ok) throw new Error('Failed to fetch chat history')
  return res.json()
}

export async function sendChatMessage(lessonId, message) {
  const res = await fetch(`${API_BASE}/api/lessons/${lessonId}/chat`, {
    method:  'POST',
    headers: { 'Content-Type': 'application/json' },
    body:    JSON.stringify({ message }),
  })
  if (!res.ok) throw new Error('Failed to send message')
  return res.body.getReader()
}