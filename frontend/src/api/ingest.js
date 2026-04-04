const API_BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

export async function ingestClassPDF(domainId, file) {
  const form = new FormData()
  form.append('domain_id', domainId)
  form.append('file', file)

  const res = await fetch(`${API_BASE}/api/ingest/class-pdf`, {
    method: 'POST',
    body:   form,
  })
  if (!res.ok) {
    const err = await res.json()
    throw new Error(err.detail ?? 'Class PDF ingest failed')
  }
  return res.json()
}

export async function ingestHTML(lessonId, html) {
  const res = await fetch(`${API_BASE}/api/ingest/html`, {
    method:  'POST',
    headers: { 'Content-Type': 'application/json' },
    body:    JSON.stringify({ lesson_id: lessonId, html }),
  })
  if (!res.ok) {
    const err = await res.json()
    throw new Error(err.detail ?? 'HTML ingest failed')
  }
  return res.json()
}

export async function ingestBookPDF(domainId, file) {
  const form = new FormData()
  form.append('domain_id', domainId)
  form.append('file', file)

  const res = await fetch(`${API_BASE}/api/ingest/book-pdf`, {
    method: 'POST',
    body:   form,
  })
  if (!res.ok) throw new Error('Book PDF ingest failed')
  // Returns a stream of progress lines
  return res.body.getReader()
}