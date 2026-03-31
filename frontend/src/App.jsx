import { useState, useEffect } from 'react'
import Navbar from './components/Navbar'
import Sidebar from './components/Sidebar'
import Dashboard from './components/Dashboard'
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
    setActiveDomain(domain.id === activeDomain ? null : domain.id)
  }

  return (
    <>
      <Navbar />
      <div className="app-body">
        <Sidebar
          domains={domains}
          activeDomainId={activeDomain}
          onSelect={handleSelect}
          onDomainCreated={handleDomainCreated}
        />
        <main className="main-content">
          {loading && <p className="text-muted">Loading...</p>}
          {error   && <p style={{ color: 'var(--danger)' }}>API error: {error}</p>}
          {!loading && !error && (
            <Dashboard domains={domains} activeDomainId={activeDomain} />
          )}
        </main>
      </div>
    </>
  )
}