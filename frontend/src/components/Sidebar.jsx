import { useState } from 'react'
import { createDomain } from '../api/domains'

export default function Sidebar({ domains, activeDomainId, onSelect, onDomainCreated }) {
  const [showModal, setShowModal] = useState(false)
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [error, setError] = useState(null)
  const [saving, setSaving] = useState(false)

  async function handleCreate(e) {
    e.preventDefault()
    if (!name.trim()) return
    setSaving(true)
    setError(null)
    try {
      const domain = await createDomain({ name: name.trim(), description: description.trim() })
      onDomainCreated(domain)
      setName('')
      setDescription('')
      setShowModal(false)
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <>
      <aside className="sidebar">
        <div className="sidebar-header">
          <h3>Domains</h3>
          <button
            className="sidebar-add-btn"
            title="Add domain"
            onClick={() => setShowModal(true)}
          >
            +
          </button>
        </div>

        {domains.length === 0 && (
          <div style={{ padding: '20px 16px', color: 'var(--gray-600)', fontSize: '0.85rem' }}>
            No domains yet. Hit + to add one.
          </div>
        )}

        {domains.map(d => (
          <div
            key={d.id}
            className={`domain-item ${d.id === activeDomainId ? 'active' : ''}`}
            onClick={() => onSelect(d)}
          >
            {d.name}
          </div>
        ))}
      </aside>

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <h2>New Domain</h2>
            <form onSubmit={handleCreate}>
              <div className="flex-col gap-2 mb-4">
                <label htmlFor="domain-name">Domain name</label>
                <input
                  id="domain-name"
                  className="input"
                  placeholder="e.g. Stack Buffer Overflows"
                  value={name}
                  onChange={e => setName(e.target.value)}
                  autoFocus
                />
              </div>
              <div className="flex-col gap-2 mb-4">
                <label htmlFor="domain-desc">Description (optional)</label>
                <textarea
                  id="domain-desc"
                  className="input"
                  placeholder="What does this domain cover?"
                  value={description}
                  onChange={e => setDescription(e.target.value)}
                />
              </div>
              {error && (
                <p style={{ color: 'var(--danger)', fontSize: '0.85rem', marginBottom: '12px' }}>
                  {error}
                </p>
              )}
              <div className="flex gap-2 justify-between">
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => setShowModal(false)}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn btn-primary"
                  disabled={saving || !name.trim()}
                >
                  {saving ? 'Creating...' : 'Create Domain'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  )
}