export default function ChatMessage({ role, content, sources, confidence }) {
  const isUser = role === 'user'

  return (
    <div className={`chat-message chat-message--${isUser ? 'user' : 'assistant'}`}>
      <span className="message-label">{isUser ? 'Client Query' : 'Legal Analysis'}</span>
      <div className="chat-message__bubble">
        <div className="chat-message__content">{content}</div>

        {!isUser && confidence != null && (
          <div className="chat-message__meta">
            <div className="chat-message__confidence">
              <span>Confidence: {((confidence ?? 0) * 100).toFixed(1)}%</span>
              <div className="confidence-bar">
                <div
                  className="confidence-fill"
                  style={{ width: `${(confidence ?? 0) * 100}%` }}
                />
              </div>
            </div>

            {sources != null && sources.length > 0 && (
              <div className="sources-container">
                {sources.slice(0, 3).map((src, i) => (
                  <div key={i} className="source-tag">
                    <span className="icon">📄</span>
                    <b>{src.act}</b>
                    <span>{src.section}</span>
                    <span className="match-score">{((src.similarity_score ?? 0) * 100).toFixed(0)}% Match</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

