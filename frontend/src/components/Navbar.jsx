export default function Navbar({ onHome, onAugment, augmentActive }) {
  return (
    <nav className="navbar">
      <span className="navbar-brand">
        OSED <span>// exploit dev tutor</span>
      </span>
      <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
        <button
          className="btn btn-ghost btn-sm"
          onClick={onAugment}
          style={{
            color:       augmentActive ? 'var(--amber)' : 'var(--cream)',
            borderColor: augmentActive ? 'var(--amber)' : 'var(--brown-light)',
          }}
        >
          ⊕ Augment
        </button>
        <button
          className="btn btn-ghost btn-sm"
          onClick={onHome}
          style={{ color: 'var(--cream)', borderColor: 'var(--brown-light)' }}
        >
          ← Dashboard
        </button>
      </div>
    </nav>
  )
}