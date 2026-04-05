export default function GradingModal({ visible }) {
  if (!visible) return null

  return (
    <div style={{
      position:       'fixed',
      inset:          0,
      background:     'rgba(61,32,8,0.45)',
      backdropFilter: 'blur(2px)',
      display:        'flex',
      alignItems:     'center',
      justifyContent: 'center',
      zIndex:         1000,
    }}>
      <div style={{
        background:   'var(--white)',
        borderRadius: 'var(--radius-lg)',
        padding:      '36px 48px',
        display:      'flex',
        flexDirection:'column',
        alignItems:   'center',
        gap:          '20px',
        boxShadow:    'var(--shadow-lg)',
        minWidth:     '260px',
      }}>
        <ChaseSpinner />
        <div style={{ textAlign: 'center' }}>
          <p style={{
            fontWeight: 700,
            fontSize:   '1rem',
            color:      'var(--brown)',
            marginBottom:'4px',
          }}>
            Grading your answer
          </p>
          <p style={{
            fontSize: '0.82rem',
            color:    'var(--text-muted)',
          }}>
            Local AI is reviewing your submission.<br/>
            This takes 30–60 seconds on CPU.
          </p>
        </div>
      </div>
    </div>
  )
}

function ChaseSpinner() {
  const count  = 8
  const size   = 10
  const radius = 28

  return (
    <>
      <style>{`
        @keyframes chase-fade {
          0%, 100% { background: var(--success); opacity: 1;   }
          50%       { background: var(--gray-200); opacity: 0.2; }
        }
      `}</style>
      <div style={{ position: 'relative', width: 80, height: 80 }}>
        {Array.from({ length: count }).map((_, i) => {
          const angle  = (i / count) * 360
          const rad    = (angle * Math.PI) / 180
          const x      = 40 + radius * Math.cos(rad) - size / 2
          const y      = 40 + radius * Math.sin(rad) - size / 2
          const delay  = `${(i / count) * 0.8}s`

          return (
            <div
              key={i}
              style={{
                position:     'absolute',
                left:         x,
                top:          y,
                width:        size,
                height:       size,
                borderRadius: '2px',
                background:   'var(--success)',
                animation:    `chase-fade 0.8s ${delay} ease-in-out infinite`,
              }}
            />
          )
        })}
      </div>
    </>
  )
}