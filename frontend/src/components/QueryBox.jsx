import { useState } from 'react'

const MAX_LENGTH = 500

export default function QueryBox({ onSubmit, loading }) {
  const [query, setQuery] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    const trimmed = query.trim()
    if (!trimmed) return
    if (trimmed.length > MAX_LENGTH) return
    onSubmit(trimmed)
  }

  const canSubmit = !loading && query.trim().length > 0 && query.length <= MAX_LENGTH

  return (
    <section className="query-box" aria-label="Ask a legal question">
      <form onSubmit={handleSubmit}>
        <textarea
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="e.g. What does Article 21 say? When can police arrest without a warrant?"
          maxLength={MAX_LENGTH}
          disabled={loading}
          aria-label="Legal query"
        />
        <p className="meta">
          {query.length} / {MAX_LENGTH} characters
        </p>
        <button type="submit" disabled={!canSubmit}>
          {loading ? (
            <>
              <span className="spinner" aria-hidden />
              Asking…
            </>
          ) : (
            'Ask'
          )}
        </button>
      </form>
    </section>
  )
}
