import { useState, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import { getDashboard } from '../api/dashboard'

const STATUS_COLORS = {
  mastered:   'var(--success)',
  inprogress: 'var(--info)',
  struggling: 'var(--danger)',
  todo:       'var(--gray-400)',
}

function ProgressBar({ todo, inprogress, struggling, mastered, total }) {
  if (!total) return null
  const pct = v => `${Math.round((v / total) * 100)}%`
  return (
    <div style={{
      display:      'flex',
      height:       '6px',
      borderRadius: '3px',
      overflow:     'hidden',
      background:   'var(--gray-200)',
      marginTop:    '8px',
    }}>
      {mastered   > 0 && <div style={{ width: pct(mastered),   background: 'var(--success)' }}/>}
      {inprogress > 0 && <div style={{ width: pct(inprogress), background: 'var(--info)'    }}/>}
      {struggling > 0 && <div style={{ width: pct(struggling), background: 'var(--danger)'  }}/>}
    </div>
  )
}

function StatCard({ value, label, color }) {
  return (
    <div className="stat-card">
      <div className="stat-value" style={{ color: color ?? 'var(--amber)' }}>
        {value}
      </div>
      <div className="stat-label">{label}</div>
    </div>
  )
}

export default function Dashboard() {
  const [data,        setData]        = useState(null)
  const [loading,     setLoading]     = useState(true)
  const [error,       setError]       = useState(null)
  const [suggestions, setSuggestions] = useState(null)
  const [loadingSug,  setLoadingSug]  = useState(false)

  useEffect(() => {
    getDashboard(false)
      .then(setData)
      .catch(err => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  async function fetchSuggestions() {
    setLoadingSug(true)
    try {
      const fresh = await getDashboard(true)
      setSuggestions(fresh.suggestions)
      setData(fresh)
    } catch (err) {
      setSuggestions(`Error: ${err.message}`)
    } finally {
      setLoadingSug(false)
    }
  }

  if (loading) return <p className="text-muted">Loading dashboard...</p>
  if (error)   return <p style={{ color: 'var(--danger)' }}>Error: {error}</p>
  if (!data)   return null

  const hasStruggling = data.struggling > 0

  return (
    <div>
      <div style={{ display: 'flex', alignItems: 'flex-start',
        justifyContent: 'space-between', marginBottom: '8px' }}>
        <div>
          <h1 style={{ marginBottom: '4px' }}>Dashboard</h1>
          <p className="text-muted">Your OSED study progress at a glance.</p>
        </div>
      </div>

      {/* Stat cards */}
      <div className="stats-grid" style={{ marginBottom: '28px' }}>
        <StatCard value={data.total_domains}    label="Domains" />
        <StatCard value={data.lessons_complete} label="Lessons active" />
        <StatCard
          value={data.mastered}
          label="Mastered"
          color="var(--success)"
        />
        <StatCard
          value={data.struggling}
          label="Struggling"
          color={data.struggling > 0 ? 'var(--danger)' : 'var(--success)'}
        />
        <StatCard
          value={data.due_today}
          label="Due for review"
          color={data.due_today > 0 ? 'var(--amber)' : 'var(--success)'}
        />
      </div>

      {/* AI Suggestions */}
      {hasStruggling && (
        <div style={{
          background:   'var(--white)',
          border:       '1.5px solid var(--amber)',
          borderRadius: 'var(--radius-lg)',
          padding:      '20px',
          marginBottom: '28px',
        }}>
          <div style={{ display: 'flex', alignItems: 'center',
            justifyContent: 'space-between', marginBottom: '12px' }}>
            <h2 style={{ fontSize: '1.1rem' }}>Study Suggestions</h2>
            {!suggestions && (
              <button
                className="btn btn-secondary btn-sm"
                onClick={fetchSuggestions}
                disabled={loadingSug}
              >
                {loadingSug ? 'Generating...' : '✦ Generate suggestions'}
              </button>
            )}
          </div>
          {suggestions ? (
            <div className="markdown-body" style={{ fontSize: '0.9rem' }}>
              <ReactMarkdown>{suggestions}</ReactMarkdown>
            </div>
          ) : (
            <p className="text-muted text-sm">
              You have {data.struggling} struggling lesson
              {data.struggling !== 1 ? 's' : ''}.
              Generate AI suggestions to get a targeted study plan.
            </p>
          )}
        </div>
      )}

      {/* Domain list */}
      <h2 style={{ marginBottom: '16px' }}>Domains</h2>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
        {data.domains.map(domain => (
          <div
            key={domain.id}
            style={{
              background:   'var(--white)',
              borderRadius: 'var(--radius-lg)',
              padding:      '18px 20px',
              border:       domain.struggling > 0
                ? '1.5px solid var(--danger)'
                : '1.5px solid var(--gray-200)',
              boxShadow: 'var(--shadow)',
            }}
          >
            {/* Domain header */}
            <div style={{ display: 'flex', alignItems: 'flex-start',
              justifyContent: 'space-between', marginBottom: '6px' }}>
              <div style={{ flex: 1, minWidth: 0 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <h3 style={{ marginBottom: '2px' }}>{domain.name}</h3>
                  {domain.struggling > 0 && (
                    <span className="badge badge-danger">
                      {domain.struggling} struggling
                    </span>
                  )}
                  {!domain.has_activity && (
                    <span className="badge badge-neutral">not started</span>
                  )}
                </div>
                {domain.description && (
                  <p className="text-sm text-muted">{domain.description}</p>
                )}
              </div>
              {/* Mini stat pills */}
              <div style={{ display: 'flex', gap: '6px', flexShrink: 0,
                marginLeft: '12px', flexWrap: 'wrap', justifyContent: 'flex-end' }}>
                {domain.mastered > 0 && (
                  <span className="badge badge-mastered">
                    {domain.mastered} mastered
                  </span>
                )}
                {domain.inprogress > 0 && (
                  <span className="badge badge-inprogress">
                    {domain.inprogress} in progress
                  </span>
                )}
                <span className="badge badge-neutral">
                  {domain.total_lessons} lessons
                </span>
              </div>
            </div>

            {/* Progress bar */}
            <ProgressBar
              total      = {domain.total_lessons}
              mastered   = {domain.mastered}
              inprogress = {domain.inprogress}
              struggling = {domain.struggling}
              todo       = {domain.todo}
            />

            {/* Struggling lessons detail */}
            {domain.struggling_lessons.length > 0 && (
              <div style={{ marginTop: '12px' }}>
                <p style={{ fontSize: '0.75rem', fontWeight: 700,
                  textTransform: 'uppercase', letterSpacing: '0.5px',
                  color: 'var(--danger)', marginBottom: '6px' }}>
                  Needs attention
                </p>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
                  {domain.struggling_lessons.map(l => (
                    <div key={l.id} style={{
                      display:      'flex',
                      alignItems:   'center',
                      justifyContent: 'space-between',
                      padding:      '6px 10px',
                      background:   'var(--danger-light)',
                      borderRadius: 'var(--radius)',
                      fontSize:     '0.83rem',
                    }}>
                      <span style={{ color: 'var(--brown)' }}>{l.title}</span>
                      {l.grade != null && (
                        <span style={{ color: 'var(--danger)', fontWeight: 700,
                          fontSize: '0.78rem' }}>
                          {Math.round(l.grade * 100)}%
                        </span>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}