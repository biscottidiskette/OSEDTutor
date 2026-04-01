import { useState, useEffect, useRef } from 'react'
import ReactMarkdown from 'react-markdown'
import { getLessons, getLesson, generateLesson } from '../api/lessons'
import AssignmentPanel from './AssignmentPanel'

const STATUS_BADGE = {
  todo:       'badge badge-todo',
  inprogress: 'badge badge-inprogress',
  struggling: 'badge badge-struggling',
  mastered:   'badge badge-mastered',
}

const STATUS_LABEL = {
  todo:       'To Do',
  inprogress: 'In Progress',
  struggling: 'Struggling',
  mastered:   'Mastered',
}

export default function LessonPanel({ domain }) {
  const [lessons, setLessons]             = useState([])
  const [activeLesson, setActiveLesson]   = useState(null)
  const [lessonContent, setLessonContent] = useState('')
  const [generating, setGenerating]       = useState(false)
  const [loading, setLoading]             = useState(false)
  const contentRef                        = useRef(null)

  useEffect(() => {
    if (!domain) return
    setLoading(true)
    getLessons(domain.id)
      .then(data => {
        setLessons(data)
        setActiveLesson(null)
        setLessonContent('')
      })
      .finally(() => setLoading(false))
  }, [domain?.id])

  useEffect(() => {
    if (contentRef.current) {
      contentRef.current.scrollTop = contentRef.current.scrollHeight
    }
  }, [lessonContent])

  async function handleSelectLesson(lesson) {
    // Always eager-fetch the full lesson record so content,
    // assignment_type and assignment_prompt are all populated
    const full = await getLesson(lesson.id)
    setActiveLesson(full)
    setLessonContent('')

    if (full.content) {
      setLessonContent(full.content)
      return
    }

    await streamLesson(full.id, false)
  }

  async function streamLesson(lessonId, force) {
    setGenerating(true)
    setLessonContent('')
    try {
      const reader  = await generateLesson(lessonId, force)
      const decoder = new TextDecoder()
      let full      = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        const chunk = decoder.decode(value, { stream: true })
        full += chunk
        setLessonContent(prev => prev + chunk)
      }

      setLessons(prev =>
        prev.map(l => l.id === lessonId ? { ...l, content: full } : l)
      )
      setActiveLesson(prev => prev ? { ...prev, content: full } : prev)
    } catch (err) {
      setLessonContent(`Error generating lesson: ${err.message}`)
    } finally {
      setGenerating(false)
    }
  }

  if (!domain) return null

  return (
    <div style={{ display: 'flex', height: '100%', overflow: 'hidden' }}>

      {/* Main area */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', minWidth: 0, overflow: 'hidden' }}>
        {!activeLesson ? (
          <div className="empty-state" style={{ margin: 'auto' }}>
            <div style={{ fontSize: '2rem', marginBottom: '12px' }}>📖</div>
            <h3>{domain.name}</h3>
            <p style={{ marginTop: '8px' }}>Select a lesson from the right panel to begin.</p>
          </div>
        ) : (
          <>
            {/* Header */}
            <div style={{
              padding: '14px 24px',
              borderBottom: '1px solid var(--gray-200)',
              background: 'var(--white)',
              display: 'flex', alignItems: 'center', justifyContent: 'space-between',
              flexShrink: 0,
            }}>
              <div>
                <h2 style={{ fontSize: '1.1rem', marginBottom: '2px' }}>
                  {activeLesson.title}
                </h2>
                <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                  {domain.name}
                </span>
              </div>
              <button
                className="btn btn-secondary btn-sm"
                onClick={() => streamLesson(activeLesson.id, true)}
                disabled={generating}
              >
                {generating ? 'Generating...' : '↺ Regenerate'}
              </button>
            </div>

            {/* Lesson content — 2/3 */}
            <div
              ref={contentRef}
              style={{
                flex: '0 0 65%',
                overflowY: 'auto',
                padding: '24px 32px',
                background: 'var(--cream)',
              }}
            >
              {generating && !lessonContent && (
                <span style={{ color: 'var(--text-muted)', fontFamily: 'monospace' }}>
                  Generating lesson...
                </span>
              )}
              <div className="markdown-body">
                <ReactMarkdown>{lessonContent}</ReactMarkdown>
              </div>
              {generating && (
                <span style={{
                  display: 'inline-block', width: '8px', height: '14px',
                  background: 'var(--amber)', marginLeft: '2px',
                  animation: 'blink 1s step-end infinite',
                }}/>
              )}
            </div>

            {/* Assignment — 1/3 */}
            <div style={{
              flex: '0 0 35%',
              overflowY: 'auto',
              display: 'flex',
              flexDirection: 'column',
              minHeight: 0,
            }}>
              <AssignmentPanel
                lesson={activeLesson}
                onGraded={(grade) => {
                  setLessons(prev =>
                    prev.map(l =>
                      l.id === activeLesson.id
                        ? { ...l, status: grade.status }
                        : l
                    )
                  )
                  setActiveLesson(prev => prev ? { ...prev, status: grade.status } : prev)
                }}
              />
            </div>
          </>
        )}
      </div>

      {/* Right panel — lesson list */}
      <div style={{
        width: '260px', minWidth: '260px',
        borderLeft: '1px solid var(--gray-200)',
        background: 'var(--gray-100)',
        display: 'flex', flexDirection: 'column',
        overflowY: 'auto',
        flexShrink: 0,                  // prevents it collapsing
      }}>
        <div style={{
          padding: '12px 16px',
          borderBottom: '1px solid var(--gray-200)',
          background: 'var(--white)',
          flexShrink: 0,
        }}>
          <h3 style={{ fontSize: '0.8rem', textTransform: 'uppercase',
            letterSpacing: '1px', color: 'var(--text-muted)' }}>
            Lessons
          </h3>
        </div>

        {loading && (
          <p style={{ padding: '16px', color: 'var(--text-muted)', fontSize: '0.85rem' }}>
            Loading...
          </p>
        )}

        {lessons.map(lesson => (
          <div
            key={lesson.id}
            onClick={() => handleSelectLesson(lesson)}
            style={{
              padding: '10px 14px',
              cursor: 'pointer',
              borderLeft: `3px solid ${
                activeLesson?.id === lesson.id ? 'var(--amber)' : 'transparent'
              }`,
              background: activeLesson?.id === lesson.id
                ? 'var(--amber-pale)' : 'transparent',
              transition: 'var(--transition)',
              borderBottom: '1px solid var(--gray-200)',
            }}
          >
            <div style={{
              fontSize: '0.85rem', color: 'var(--text)',
              fontWeight: activeLesson?.id === lesson.id ? 600 : 400,
              marginBottom: '4px',
            }}>
              {lesson.title}
            </div>
            <span className={STATUS_BADGE[lesson.status] ?? 'badge badge-todo'}>
              {STATUS_LABEL[lesson.status] ?? lesson.status}
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}