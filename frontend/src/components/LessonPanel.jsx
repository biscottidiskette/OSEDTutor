import { useState, useEffect, useRef } from 'react'
import ReactMarkdown from 'react-markdown'
import { getLessons, getLesson, generateLesson } from '../api/lessons'
import AssignmentPanel from './AssignmentPanel'
import ChatPanel from './ChatPanel'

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

  // Right panel — lesson list (shared between both states)
  const lessonListItems = (
    <>
      <div style={{
        padding:      '10px 14px',
        borderBottom: '1px solid var(--gray-200)',
        background:   'var(--white)',
        flexShrink:   0,
      }}>
        <h3 style={{
          fontSize:      '0.75rem',
          textTransform: 'uppercase',
          letterSpacing: '1px',
          color:         'var(--text-muted)',
        }}>
          Lessons
        </h3>
      </div>

      <div style={{ flex: 1, overflowY: 'auto', minHeight: 0 }}>
        {loading && (
          <p style={{ padding: '14px', color: 'var(--text-muted)', fontSize: '0.82rem' }}>
            Loading...
          </p>
        )}
        {lessons.map(lesson => (
          <div
            key={lesson.id}
            onClick={() => handleSelectLesson(lesson)}
            style={{
              padding:    '9px 12px',
              cursor:     'pointer',
              borderLeft: `3px solid ${
                activeLesson?.id === lesson.id ? 'var(--amber)' : 'transparent'
              }`,
              background: activeLesson?.id === lesson.id
                ? 'var(--amber-pale)' : 'transparent',
              transition:   'var(--transition)',
              borderBottom: '1px solid var(--gray-200)',
            }}
          >
            <div style={{
              fontSize:   '0.82rem',
              color:      'var(--text)',
              fontWeight: activeLesson?.id === lesson.id ? 600 : 400,
              marginBottom: '4px',
              lineHeight: '1.3',
            }}>
              {lesson.title}
            </div>
            <span className={STATUS_BADGE[lesson.status] ?? 'badge badge-todo'}>
              {STATUS_LABEL[lesson.status] ?? lesson.status}
            </span>
          </div>
        ))}
      </div>
    </>
  )

  const rightPanel = (
    <div style={{
      width:      '240px',
      flexShrink: 0,
      borderLeft: '1px solid var(--gray-200)',
      display:    'flex',
      flexDirection: 'column',
      overflow:   'hidden',
    }}>
      {/* Top half — lesson list */}
      <div style={{
        flex:      1,
        display:   'flex',
        flexDirection: 'column',
        minHeight: 0,
        borderBottom: '2px solid var(--gray-200)',
        background: 'var(--gray-100)',
      }}>
        {lessonListItems}
      </div>

      {/* Bottom half — chat */}
      <div style={{
        flex:    1,
        minHeight: 0,
        display: 'flex',
        flexDirection: 'column',
      }}>
        <ChatPanel lesson={activeLesson} />
      </div>
    </div>
  )

  // Empty state — no lesson selected
  if (!activeLesson) {
    return (
      <div style={{ display: 'flex', width: '100%', height: '100%', overflow: 'hidden' }}>
        <div style={{
          flex: 1, display: 'flex', alignItems: 'center',
          justifyContent: 'center',
        }}>
          <div className="empty-state">
            <div style={{ fontSize: '2rem', marginBottom: '12px' }}>📖</div>
            <h3>{domain.name}</h3>
            <p style={{ marginTop: '8px' }}>Select a lesson from the right panel to begin.</p>
          </div>
        </div>
        {rightPanel}
      </div>
    )
  }

  // Active lesson — vertical split: header / lesson(2/3) / assignment(1/3)
  return (
    <div style={{ display: 'flex', width: '100%', height: '100%', overflow: 'hidden' }}>

      {/* Left: lesson + assignment stacked */}
      <div style={{ flex: 1, minWidth: 0, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>

        {/* Header */}
        <div style={{
          padding: '12px 20px',
          borderBottom: '1px solid var(--gray-200)',
          background: 'var(--white)',
          display: 'flex', alignItems: 'center', justifyContent: 'space-between',
          flexShrink: 0,
        }}>
          <div style={{ minWidth: 0 }}>
            <h2 style={{ fontSize: '1rem', marginBottom: '1px',
              whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
              {activeLesson.title}
            </h2>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
              {domain.name}
            </span>
          </div>
          <button
            className="btn btn-secondary btn-sm"
            style={{ flexShrink: 0, marginLeft: '12px' }}
            onClick={() => streamLesson(activeLesson.id, true)}
            disabled={generating}
          >
            {generating ? 'Generating...' : '↺ Regenerate'}
          </button>
        </div>

        {/* Lesson content — 65% of remaining height */}
        <div
          ref={contentRef}
          style={{
            flex: '65',
            overflowY: 'auto',
            padding: '20px 28px',
            background: 'var(--cream)',
            minHeight: 0,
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

        {/* Assignment — 35% of remaining height */}
        <div style={{
          flex: '35',
          overflowY: 'auto',
          minHeight: 0,
          borderTop: '2px solid var(--gray-200)',
        }}>
          <AssignmentPanel
            lesson={activeLesson}
            onGraded={(grade) => {
              setLessons(prev =>
                prev.map(l =>
                  l.id === activeLesson.id ? { ...l, status: grade.status } : l
                )
              )
              setActiveLesson(prev => prev ? { ...prev, status: grade.status } : prev)
            }}
          />
        </div>
      </div>

      {/* Right: lesson list */}
      {rightPanel}
    </div>
  )
}