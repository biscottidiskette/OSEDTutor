import { useState, useEffect, useRef } from 'react'
import ReactMarkdown from 'react-markdown'
import { getChatHistory, sendChatMessage } from '../api/chat'

export default function ChatPanel({ lesson }) {
  const [messages,  setMessages]  = useState([])
  const [input,     setInput]     = useState('')
  const [streaming, setStreaming] = useState(false)
  const [error,     setError]     = useState(null)
  const bottomRef                 = useRef(null)
  const inputRef                  = useRef(null)

  // Load history when lesson changes
  useEffect(() => {
    if (!lesson?.id || !lesson?.content) return
    setMessages([])
    setInput('')
    setError(null)

    getChatHistory(lesson.id)
      .then(data => setMessages(data.messages ?? []))
      .catch(err => setError(err.message))
  }, [lesson?.id])

  // Scroll to bottom on new messages
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  async function handleSend() {
    const text = input.trim()
    if (!text || streaming) return

    setInput('')
    setError(null)

    // Optimistically add user message
    const userMsg = { role: 'user', content: text }
    setMessages(prev => [...prev, userMsg])

    // Add streaming assistant placeholder
    setMessages(prev => [...prev, { role: 'assistant', content: '' }])
    setStreaming(true)

    try {
      const reader  = await sendChatMessage(lesson.id, text)
      const decoder = new TextDecoder()
      let full      = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        const chunk = decoder.decode(value, { stream: true })
        full += chunk
        setMessages(prev => {
          const updated = [...prev]
          updated[updated.length - 1] = { role: 'assistant', content: full }
          return updated
        })
      }
    } catch (err) {
      setError(err.message)
      setMessages(prev => prev.slice(0, -1)) // remove empty placeholder
    } finally {
      setStreaming(false)
      inputRef.current?.focus()
    }
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const isEmpty = messages.length === 0

  return (
    <div style={{
      display:       'flex',
      flexDirection: 'column',
      height:        '100%',
      background:    'var(--white)',
      borderTop:     '2px solid var(--gray-200)',
    }}>
      {/* Chat header */}
      <div style={{
        padding:      '8px 14px',
        borderBottom: '1px solid var(--gray-200)',
        flexShrink:   0,
      }}>
        <h3 style={{
          fontSize:      '0.75rem',
          textTransform: 'uppercase',
          letterSpacing: '1px',
          color:         'var(--text-muted)',
        }}>
          Ask a question
        </h3>
      </div>

      {/* Message list */}
      <div style={{
        flex:      1,
        overflowY: 'auto',
        padding:   '12px 14px',
        display:   'flex',
        flexDirection: 'column',
        gap:       '10px',
        minHeight: 0,
      }}>
        {isEmpty && !error && (
          <p style={{
            color:    'var(--text-muted)',
            fontSize: '0.82rem',
            textAlign:'center',
            marginTop:'20px',
          }}>
            Confused about something in this lesson?<br/>Ask here.
          </p>
        )}

        {messages.map((msg, i) => (
          <div key={i} style={{
            display:       'flex',
            flexDirection: 'column',
            alignItems:    msg.role === 'user' ? 'flex-end' : 'flex-start',
          }}>
            <div style={{
              maxWidth:     '90%',
              padding:      '8px 12px',
              borderRadius: msg.role === 'user'
                ? '12px 12px 2px 12px'
                : '12px 12px 12px 2px',
              background: msg.role === 'user'
                ? 'var(--amber)'
                : 'var(--gray-100)',
              color: msg.role === 'user'
                ? 'var(--white)'
                : 'var(--text)',
              fontSize:   '0.85rem',
              lineHeight: '1.5',
            }}>
              {msg.role === 'user' ? (
                msg.content
              ) : (
                <div className="markdown-body" style={{ fontSize: '0.85rem' }}>
                  <ReactMarkdown>{msg.content}</ReactMarkdown>
                  {streaming && i === messages.length - 1 && (
                    <span style={{
                      display:    'inline-block',
                      width:      '6px',
                      height:     '12px',
                      background: 'var(--amber)',
                      marginLeft: '2px',
                      animation:  'blink 1s step-end infinite',
                    }}/>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}

        {error && (
          <p style={{ color: 'var(--danger)', fontSize: '0.8rem' }}>{error}</p>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Input area */}
      <div style={{
        padding:      '10px 14px',
        borderTop:    '1px solid var(--gray-200)',
        display:      'flex',
        gap:          '8px',
        flexShrink:   0,
        background:   'var(--white)',
      }}>
        <textarea
          ref={inputRef}
          className="input"
          style={{
            flex:       1,
            minHeight:  '38px',
            maxHeight:  '80px',
            resize:     'none',
            fontSize:   '0.85rem',
            padding:    '8px 10px',
            lineHeight: '1.4',
          }}
          placeholder="Ask about this lesson... (Enter to send, Shift+Enter for newline)"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={streaming || !lesson?.content}
        />
        <button
          className="btn btn-primary btn-sm"
          onClick={handleSend}
          disabled={streaming || !input.trim() || !lesson?.content}
          style={{ alignSelf: 'flex-end', flexShrink: 0 }}
        >
          {streaming ? '...' : 'Send'}
        </button>
      </div>
    </div>
  )
}