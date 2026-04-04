import { useState, useEffect } from 'react'
import Navbar from './components/Navbar'
import Sidebar from './components/Sidebar'
import Dashboard from './components/Dashboard'
import LessonPanel from './components/LessonPanel'
import IngestPanel from './components/IngestPanel'
import { getDomains } from './api/domains'

export default function App() {
  const [domains, setDomains]           = useState([])
  const [activeDomain, setActiveDomain] = useState(null)
  const [activeLesson,  setActiveLesson]  = useState(null)
  const [view,          setView]          = useState('dashboard')
  const [loading, setLoading]           = useState(true)
  const [error, setError]               = useState(null)

  useEffect(() => {
    getDomains()
      .then(setDomains)
      .catch(err => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  function handleDomainCreated(domain) {
    setDomains(prev => [...prev, domain])
  }

  function handleSelect(domain) {
    setActiveDomain(prev => prev?.id === domain.id ? null : domain)
    setView('lesson')
  }

  function goHome() {
    setActiveDomain(null)
    setView('dashboard')
  }

  return (
    <>
      <Navbar
        onHome={goHome}
        onAugment={() => setView('augment')}
        augmentActive={view === 'augment'}
      />
      <div className="app-body">
        <Sidebar
          domains={domains}
          activeDomainId={activeDomain?.id}
          onSelect={handleSelect}
          onDomainCreated={handleDomainCreated}
        />
        <main className="main-content" style={{
          padding:  view === 'lesson' ? '0' : '32px',
          overflow: view === 'lesson' ? 'hidden' : 'auto',
          display:  'flex',
          flexDirection: 'column',
        }}>
          {loading && <p className="text-muted">Loading...</p>}
          {error   && <p style={{ color: 'var(--danger)' }}>API error: {error}</p>}
          {!loading && !error && view === 'dashboard' && (
            <Dashboard domains={domains} />
          )}
          {!loading && !error && view === 'lesson' && (
            <LessonPanel domain={activeDomain} />
          )}
          {!loading && !error && view === 'augment' && (
            <IngestPanel
              domains={domains}
              activeDomain={activeDomain}
              activeLesson={activeLesson}
            />
          )}
        </main>
      </div>
    </>
  )
}