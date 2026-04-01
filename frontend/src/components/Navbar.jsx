export default function Navbar({ onHome }) {
  return (
    <nav className="navbar">
      <span className="navbar-brand">
        OSED <span>// exploit dev tutor</span>
      </span>
      <button
        className="btn btn-ghost btn-sm"
        onClick={onHome}
        style={{ color: 'var(--cream)', borderColor: 'var(--brown-light)' }}
      >
        ← Dashboard
      </button>
    </nav>
  )
}