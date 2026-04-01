import { useState, useEffect } from 'react'
import Navbar from './components/Navbar'
import Sidebar from './components/Sidebar'
import Dashboard from './components/Dashboard'
import LessonPanel from './components/LessonPanel'
import { getDomains } from './api/domains'

export default function App() {
  const [domains, setDomains]           = useState([])
  const [activeDomain, setActiveDomain] = useState(null)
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
  }

  return (
    <>
      <Navbar onHome={() => setActiveDomain(null)} />
      <div className="app-body">
        <Sidebar
          domains={domains}
          activeDomainId={activeDomain?.id}
          onSelect={handleSelect}
          onDomainCreated={handleDomainCreated}
        />
        <main className="main-content" style={{
          padding: activeDomain ? '0' : '32px',
          overflow: activeDomain ? 'hidden' : 'auto',
          display: 'flex',
          flexDirection: 'column',
        }}>
          {loading && <p className="text-muted" style={{ padding: '32px' }}>Loading...</p>}
          {error   && <p style={{ color: 'var(--danger)', padding: '32px' }}>API error: {error}</p>}
          {!loading && !error && !activeDomain && (
            <Dashboard domains={domains} />
          )}
          {!loading && !error && activeDomain && (
            <LessonPanel domain={activeDomain} />
          )}
        </main>
      </div>
    </>
  )
}