import { useState } from 'react'

const MAX_LENGTH = 500

export default function ChatInput({ onSend, loading }) {
  const [query, setQuery] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    const trimmed = query.trim()
    if (!trimmed || loading) return
    if (trimmed.length > MAX_LENGTH) return
    onSend(trimmed)
    setQuery('')
  }

  const canSubmit = !loading && query.trim().length > 0 && query.length <= MAX_LENGTH

  return (
    <form className="chat-input" onSubmit={handleSubmit}>
      <textarea
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="Describe your legal concern or ask about specific laws..."
        maxLength={MAX_LENGTH}
        disabled={loading}
        rows={1}
        onKeyDown={(e) => {
          if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSubmit(e);
          }
        }}
        aria-label="Legal Question"
      />
      <div className="chat-input__row">
        <span className="chat-input__meta">
          {query.length} / {MAX_LENGTH} characters
        </span>
        <button type="submit" disabled={!canSubmit} className="chat-input__submit">
          {loading ? (
            <div className="spinner" />
          ) : (
            <>
              Submit <span className="icon">→</span>
            </>
          )}
        </button>
      </div>
    </form>

  )
}
