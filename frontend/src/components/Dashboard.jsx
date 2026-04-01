export default function Dashboard({ domains }) {
  const total    = domains.length
  // These will be real counts once lesson_status is wired in Milestone 4
  const mastered = 0
  const struggling = 0

  return (
    <div>
      <h1 style={{ marginBottom: '8px' }}>Dashboard</h1>
      <p className="text-muted" style={{ marginBottom: '24px' }}>
        Your OSED study progress at a glance.
      </p>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-value">{total}</div>
          <div className="stat-label">Domains</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">0</div>
          <div className="stat-label">Lessons complete</div>
        </div>
        <div className="stat-card">
          <div className="stat-value" style={{ color: 'var(--success)' }}>{mastered}</div>
          <div className="stat-label">Mastered</div>
        </div>
        <div className="stat-card">
          <div className="stat-value" style={{ color: 'var(--danger)' }}>{struggling}</div>
          <div className="stat-label">Struggling</div>
        </div>
      </div>

      {domains.length === 0 ? (
        <div className="empty-state">
          <div style={{ fontSize: '2.5rem', marginBottom: '12px' }}>📚</div>
          <h3>No domains yet</h3>
          <p>Add your first domain from the left sidebar to get started.</p>
        </div>
      ) : (
        <div>
          <h2 style={{ marginBottom: '16px' }}>Domains</h2>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {domains.map(d => (
              <div key={d.id} style={{
                background: 'var(--white)',
                borderRadius: 'var(--radius-lg)',
                padding: '20px',
                border: '1.5px solid var(--gray-200)',
                boxShadow: 'var(--shadow)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}>
                <div>
                  <h3 style={{ marginBottom: '4px' }}>{d.name}</h3>
                  {d.description && (
                    <p className="text-sm text-muted">{d.description}</p>
                  )}
                </div>
                <span className="badge badge-neutral" style={{ whiteSpace: 'nowrap' }}>
                  {d.lesson_count ?? 0} lessons
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}