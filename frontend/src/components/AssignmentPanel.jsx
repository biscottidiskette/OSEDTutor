import { useState } from 'react'
import { submitAssignment } from '../api/assignments'

const STATUS_COLORS = {
  mastered:   'var(--success)',
  inprogress: 'var(--info)',
  struggling: 'var(--danger)',
}

export default function AssignmentPanel({ lesson, onGraded }) {
  const [answer,     setAnswer]     = useState('')
  const [result,     setResult]     = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const [error,      setError]      = useState(null)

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

  return (
    <div style={{
      borderTop: '2px solid var(--gray-200)',
      background: 'var(--white)',
      display: 'flex',
      flexDirection: 'column',
      height: '100%',
    }}>
      {/* Panel header */}
      <div style={{
        padding: '10px 24px',
        borderBottom: '1px solid var(--gray-200)',
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
      }}>
        <h3 style={{ fontSize: '0.85rem', textTransform: 'uppercase',
          letterSpacing: '1px', color: 'var(--text-muted)' }}>
          Assignment
        </h3>
        {result && (
          <span style={{
            fontWeight: 700, fontSize: '0.9rem',
            color: STATUS_COLORS[result.status] ?? 'var(--text)',
          }}>
            {Math.round(result.grade * 100)}% — {result.status.toUpperCase()}
          </span>
        )}
      </div>

      <div style={{ flex: 1, padding: '16px 24px', overflow: 'auto' }}>
        {/* Result feedback */}
        {result && (
          <div style={{
            background: 'var(--gray-100)',
            border: `1.5px solid ${STATUS_COLORS[result.status] ?? 'var(--gray-200)'}`,
            borderRadius: 'var(--radius)',
            padding: '14px 16px',
            marginBottom: '16px',
          }}>
            <p style={{ fontSize: '0.9rem', marginBottom: '8px' }}>
              {result.feedback}
            </p>
            {result.gaps.length > 0 && (
              <>
                <p style={{ fontSize: '0.8rem', fontWeight: 600,
                  color: 'var(--text-muted)', marginBottom: '4px' }}>
                  Knowledge gaps:
                </p>
                <ul style={{ paddingLeft: '16px', fontSize: '0.85rem' }}>
                  {result.gaps.map((gap, i) => (
                    <li key={i} style={{ marginBottom: '2px' }}>{gap}</li>
                  ))}
                </ul>
              </>
            )}
            <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)',
              marginTop: '10px' }}>
              Next review in {result.interval_days} day{result.interval_days !== 1 ? 's' : ''}
            </p>
          </div>
        )}

        {error && (
          <p style={{ color: 'var(--danger)', fontSize: '0.85rem',
            marginBottom: '12px' }}>
            {error}
          </p>
        )}

        {/* Answer input */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <label htmlFor="assignment-answer">
            Write your answer — explain the concept in your own words.
            The more technical detail, the better your grade.
          </label>
          <textarea
            id="assignment-answer"
            className="input"
            style={{ minHeight: '100px', fontFamily: 'inherit', fontSize: '0.9rem' }}
            placeholder="Explain the concept, include technical details, assembly snippets, or steps as relevant..."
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
              disabled={submitting || answer.trim().length < 10}
            >
              {submitting ? 'Grading...' : 'Submit Answer'}
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}