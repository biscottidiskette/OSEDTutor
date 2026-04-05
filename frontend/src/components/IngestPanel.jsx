import { useState, useEffect } from 'react'
import { ingestClassPDF, ingestHTML, ingestBookPDF } from '../api/ingest'

const TABS = ['Class PDF', 'HTML Paste', 'Book PDF']
const API_BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

export default function IngestPanel({ domains, activeDomain, activeLesson }) {
  const [tab,      setTab]      = useState(0)
  const [status,   setStatus]   = useState(null)
  const [running,  setRunning]  = useState(false)
  const [progress, setProgress] = useState('')

  // Class PDF state
  const [classDomainId, setClassDomainId] = useState(activeDomain?.id ?? '')
  const [classFile,     setClassFile]     = useState(null)

  // HTML state
  const [htmlDomainId,  setHtmlDomainId]  = useState('')
  const [htmlLessons,   setHtmlLessons]   = useState([])
  const [htmlLessonId,  setHtmlLessonId]  = useState(activeLesson?.id ?? '')
  const [htmlContent,   setHtmlContent]   = useState('')

  // Book PDF state
  const [bookDomainId, setBookDomainId] = useState(activeDomain?.id ?? '')
  const [bookFile,     setBookFile]     = useState(null)

  // Load lessons when HTML domain changes
  useEffect(() => {
    if (!htmlDomainId) { setHtmlLessons([]); return }
    fetch(`${API_BASE}/api/domains/${htmlDomainId}/lessons`)
      .then(r => r.json())
      .then(setHtmlLessons)
      .catch(() => setHtmlLessons([]))
  }, [htmlDomainId])

  function reset() {
    setStatus(null)
    setProgress('')
  }

  async function handleClassPDF() {
    if (!classFile || !classDomainId) return
    setRunning(true); reset()
    try {
      const result = await ingestClassPDF(Number(classDomainId), classFile)
      setStatus(`Done — ${result.updated_lessons} lessons augmented (${result.method})`)
    } catch (err) {
      setStatus(`Error: ${err.message}`)
    } finally {
      setRunning(false)
    }
  }

  async function handleHTML() {
    if (!htmlContent.trim() || !htmlLessonId) return
    setRunning(true); reset()
    try {
      const result = await ingestHTML(Number(htmlLessonId), htmlContent)
      setStatus(`Done — ${result.chars_ingested.toLocaleString()} chars ingested`)
    } catch (err) {
      setStatus(`Error: ${err.message}`)
    } finally {
      setRunning(false)
    }
  }

  async function handleBookPDF() {
    if (!bookFile || !bookDomainId) return
    setRunning(true); reset()
    try {
      const reader  = await ingestBookPDF(Number(bookDomainId), bookFile)
      const decoder = new TextDecoder()
      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        setProgress(prev => prev + decoder.decode(value, { stream: true }))
      }
      setStatus('Book ingest complete')
    } catch (err) {
      setStatus(`Error: ${err.message}`)
    } finally {
      setRunning(false)
    }
  }

  const domainOptions = domains.map(d => (
    <option key={d.id} value={d.id}>{d.name}</option>
  ))

  return (
    <div style={{ maxWidth: '700px' }}>
      <h1 style={{ marginBottom: '6px' }}>Content Augmentation</h1>
      <p className="text-muted" style={{ marginBottom: '24px' }}>
        Augment lesson content with your class PDF, web references, or books.
        Lessons are regenerated and the cache is overwritten.
      </p>

      {/* Tabs */}
      <div style={{
        display:      'flex',
        gap:          '4px',
        marginBottom: '24px',
        borderBottom: '2px solid var(--gray-200)',
      }}>
        {TABS.map((t, i) => (
          <button
            key={t}
            onClick={() => { setTab(i); reset() }}
            style={{
              padding:      '8px 18px',
              border:       'none',
              background:   'none',
              cursor:       'pointer',
              fontWeight:   tab === i ? 700 : 400,
              color:        tab === i ? 'var(--amber)' : 'var(--text-muted)',
              borderBottom: tab === i
                ? '2px solid var(--amber)'
                : '2px solid transparent',
              marginBottom: '-2px',
              fontSize:     '0.9rem',
              fontFamily:   'inherit',
            }}
          >
            {t}
          </button>
        ))}
      </div>

      {/* ── Class PDF ── */}
      {tab === 0 && (
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div>
            <h3 style={{ marginBottom: '4px' }}>Class PDF</h3>
            <p className="text-sm text-muted">
              Upload your EXP-301 course PDF. Chunks will be matched to lessons
              by heading. Lesson cache is overwritten after augmentation.
            </p>
          </div>

          <div className="flex-col gap-2">
            <label>Target domain</label>
            <select
              className="input select"
              value={classDomainId}
              onChange={e => setClassDomainId(e.target.value)}
            >
              <option value="">Select domain...</option>
              {domainOptions}
            </select>
          </div>

          <div className="flex-col gap-2">
            <label>PDF file</label>
            <input
              type="file"
              accept=".pdf"
              onChange={e => setClassFile(e.target.files?.[0] ?? null)}
              className="input"
              style={{ padding: '6px' }}
            />
          </div>

          {status && (
            <p style={{
              color:    status.startsWith('Error') ? 'var(--danger)' : 'var(--success)',
              fontSize: '0.85rem',
            }}>
              {status}
            </p>
          )}

          <button
            className="btn btn-primary"
            onClick={handleClassPDF}
            disabled={running || !classFile || !classDomainId}
          >
            {running ? 'Processing...' : 'Ingest Class PDF'}
          </button>
        </div>
      )}

      {/* ── HTML Paste ── */}
      {tab === 1 && (
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div>
            <h3 style={{ marginBottom: '4px' }}>HTML Paste</h3>
            <p className="text-sm text-muted">
              Paste raw HTML from Corelan, FuzzySecurity, or other references.
              Tags are stripped and the text augments the selected lesson.
            </p>
          </div>

          <div className="flex-col gap-2">
            <label>Domain</label>
            <select
              className="input select"
              value={htmlDomainId}
              onChange={e => {
                setHtmlDomainId(e.target.value)
                setHtmlLessonId('')
              }}
            >
              <option value="">Select domain...</option>
              {domainOptions}
            </select>
          </div>

          <div className="flex-col gap-2">
            <label>Target lesson</label>
            <select
              className="input select"
              value={htmlLessonId}
              onChange={e => setHtmlLessonId(e.target.value)}
              disabled={!htmlLessons.length}
            >
              <option value="">
                {htmlDomainId ? 'Select lesson...' : 'Select a domain first'}
              </option>
              {htmlLessons.map(l => (
                <option key={l.id} value={l.id}>{l.title}</option>
              ))}
            </select>
          </div>

          <div className="flex-col gap-2">
            <label>HTML content</label>
            <textarea
              className="input"
              style={{
                minHeight:  '200px',
                fontFamily: 'monospace',
                fontSize:   '0.82rem',
              }}
              placeholder="Paste HTML here..."
              value={htmlContent}
              onChange={e => setHtmlContent(e.target.value)}
            />
          </div>

          {status && (
            <p style={{
              color:    status.startsWith('Error') ? 'var(--danger)' : 'var(--success)',
              fontSize: '0.85rem',
            }}>
              {status}
            </p>
          )}

          <button
            className="btn btn-primary"
            onClick={handleHTML}
            disabled={running || !htmlContent.trim() || !htmlLessonId}
          >
            {running ? 'Processing...' : 'Ingest HTML'}
          </button>
        </div>
      )}

      {/* ── Book PDF ── */}
      {tab === 2 && (
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div>
            <h3 style={{ marginBottom: '4px' }}>Book PDF</h3>
            <p className="text-sm text-muted">
              Upload a full book (Shellcoder's Handbook, Hacking: The Art of
              Exploitation, etc). Smart chunking splits the text without breaking
              context windows. Each chunk is routed to the most relevant lesson
              via LLM. This may take several minutes.
            </p>
          </div>

          <div className="flex-col gap-2">
            <label>Target domain</label>
            <select
              className="input select"
              value={bookDomainId}
              onChange={e => setBookDomainId(e.target.value)}
            >
              <option value="">Select domain...</option>
              {domainOptions}
            </select>
          </div>

          <div className="flex-col gap-2">
            <label>PDF file</label>
            <input
              type="file"
              accept=".pdf"
              onChange={e => setBookFile(e.target.files?.[0] ?? null)}
              className="input"
              style={{ padding: '6px' }}
            />
          </div>

          {progress && (
            <pre style={{
              background:   'var(--brown)',
              color:        'var(--cream)',
              padding:      '12px',
              borderRadius: 'var(--radius)',
              fontSize:     '0.8rem',
              maxHeight:    '200px',
              overflowY:    'auto',
              whiteSpace:   'pre-wrap',
            }}>
              {progress}
            </pre>
          )}

          {status && (
            <p style={{
              color:    status.startsWith('Error') ? 'var(--danger)' : 'var(--success)',
              fontSize: '0.85rem',
            }}>
              {status}
            </p>
          )}

          <button
            className="btn btn-primary"
            onClick={handleBookPDF}
            disabled={running || !bookFile || !bookDomainId}
          >
            {running ? 'Processing (this takes a while)...' : 'Ingest Book PDF'}
          </button>
        </div>
      )}
    </div>
  )
}