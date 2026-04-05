import { useState, useEffect } from 'react'
import { getAssignment, submitAssignment } from '../api/assignments'
import GradingModal from './GradingModal'

const TYPE_LABELS = {
  script:    'Python Script',
  commands:  'WinDbg / Shell Commands',
  assembly:  'x86 Assembly',
  analysis:  'Vulnerability Analysis',
  rop_chain: 'ROP Chain',
}

const TYPE_PLACEHOLDERS = {
  script:    'Write your Python script here...\n\nimport socket\n\nbuf = b"A" * 100\n...',
  commands:  'List your commands in order:\n\n1. !mona modules\n2. ...',
  assembly:  'Write your assembly here:\n\n; your shellcode\nxor eax, eax\n...',
  analysis:  'Identify the vulnerability and exploitation path:\n\nVulnerable function: ...\nRoot cause: ...',
  rop_chain: 'Write your ROP chain skeleton:\n\n# Gadget 1 — pop eax; ret\nrop += pack("<I", 0x...)\n...',
}

const STATUS_COLORS = {
  mastered:   'var(--success)',
  inprogress: 'var(--info)',
  struggling: 'var(--danger)',
}

export default function AssignmentPanel({ lesson, onGraded }) {
  const [assignment,  setAssignment]  = useState(null)
  const [loading,     setLoading]     = useState(false)
  const [answer,      setAnswer]      = useState('')
  const [result,      setResult]      = useState(null)
  const [submitting,  setSubmitting]  = useState(false)
  const [error,       setError]       = useState(null)

  useEffect(() => {
    if (!lesson?.id) return
    setAssignment(null)
    setResult(null)
    setAnswer('')
    setError(null)
    setLoading(true)

    getAssignment(lesson.id)
      .then(setAssignment)
      .catch(err => setError(err.message))
      .finally(() => setLoading(false))
  }, [lesson?.id, lesson?.content])

  async function handleSubmit() {
    if (!answer.trim() || answer.trim().length < 10) return
    setSubmitting(true)
    setError(null)
    setResult(null)
    try {
      const grade = await submitAssignment(lesson.id, answer.trim())
      setResult(grade)
      onGraded?.(grade)
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  const typeLabel       = TYPE_LABELS[assignment?.assignment_type] ?? 'Assignment'
  const placeholder     = TYPE_PLACEHOLDERS[assignment?.assignment_type] ?? 'Your answer...'
  const assignmentText  = assignment?.assignment_prompt ?? ''

  return (
    <div style={{
      background:    'var(--white)',
      display:       'flex',
      flexDirection: 'column',
    }}>
      <GradingModal visible={submitting} />

      {/* Panel header */}
      <div style={{
        padding:      '8px 24px',
        borderBottom: '1px solid var(--gray-200)',
        display:      'flex', alignItems: 'center', justifyContent: 'space-between',
        flexShrink:   0,
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <h3 style={{ fontSize: '0.75rem', textTransform: 'uppercase',
            letterSpacing: '1px', color: 'var(--text-muted)' }}>
            Assignment
          </h3>
          {assignment && (
            <span className="badge badge-info" style={{ fontSize: '0.7rem' }}>
              {TYPE_LABELS[assignment.assignment_type] ?? 'Assignment'}
            </span>
          )}
        </div>
        {result && (
          <span style={{
            fontWeight: 700, fontSize: '0.85rem',
            color: STATUS_COLORS[result.status] ?? 'var(--text)',
          }}>
            {Math.round(result.grade * 100)}% — {result.status.toUpperCase()}
          </span>
        )}
      </div>

      <div style={{
        flex: 1, padding: '12px 24px',
        overflow: 'auto', display: 'flex', flexDirection: 'column', gap: '10px',
      }}>

        {/* Assignment prompt */}
        {loading && (
          <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
            Generating assignment...
          </p>
        )}

        {!loading && assignment && (
          <div style={{
            background: 'var(--amber-pale)',
            border: '1.5px solid var(--amber)',
            borderRadius: 'var(--radius)',
            padding: '12px 14px',
            fontSize: '0.88rem',
            lineHeight: '1.6',
          }}>
            <span style={{
              fontSize: '0.7rem', fontWeight: 700,
              textTransform: 'uppercase', letterSpacing: '1px',
              color: 'var(--amber)', display: 'block', marginBottom: '4px',
            }}>
              Task
            </span>
            {assignmentText}
          </div>
        )}

        {/* Grade result */}
        {result && (
          <div style={{
            background: 'var(--gray-100)',
            border: `1.5px solid ${STATUS_COLORS[result.status] ?? 'var(--gray-200)'}`,
            borderRadius: 'var(--radius)',
            padding: '12px 14px',
            fontSize: '0.88rem',
          }}>
            <p style={{ marginBottom: '6px' }}>{result.feedback}</p>
            {result.gaps.length > 0 && (
              <>
                <p style={{ fontSize: '0.75rem', fontWeight: 700,
                  color: 'var(--text-muted)', marginBottom: '4px',
                  textTransform: 'uppercase', letterSpacing: '0.5px' }}>
                  Gaps
                </p>
                <ul style={{ paddingLeft: '16px', fontSize: '0.82rem' }}>
                  {result.gaps.map((gap, i) => (
                    <li key={i} style={{ marginBottom: '2px' }}>{gap}</li>
                  ))}
                </ul>
              </>
            )}
            <p style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '8px' }}>
              Next review in {result.interval_days} day{result.interval_days !== 1 ? 's' : ''}
            </p>
          </div>
        )}

        {error && (
          <p style={{ color: 'var(--danger)', fontSize: '0.85rem' }}>{error}</p>
        )}

        {/* Answer input */}
        {!loading && assignment && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', flex: 1 }}>
            <textarea
              className="input"
              style={{
                flex: 1, minHeight: '80px',
                fontFamily: 'monospace', fontSize: '0.82rem',
                lineHeight: '1.5', resize: 'none',
              }}
              placeholder={placeholder}
              value={answer}
              onChange={e => setAnswer(e.target.value)}
              disabled={submitting}
            />
            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '8px' }}>
              {result && (
                <button
                  className="btn btn-secondary btn-sm"
                  onClick={() => { setResult(null); setAnswer('') }}
                >
                  Try Again
                </button>
              )}
              <button
                className="btn btn-primary btn-sm"
                onClick={handleSubmit}
                disabled={submitting || answer.trim().length < 10 || !assignment}
              >
                {submitting ? 'Grading...' : 'Submit'}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}