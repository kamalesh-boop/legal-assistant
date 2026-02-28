import { useState, useRef, useEffect } from 'react'
import { ask } from './api'
import ChatMessage from './components/ChatMessage'
import ChatInput from './components/ChatInput'

function buildHistory(messages) {
  const out = []
  for (let i = 0; i < messages.length; i += 2) {
    const userMsg = messages[i]
    const assistantMsg = messages[i + 1]
    if (userMsg?.role === 'user' && assistantMsg?.role === 'assistant') {
      out.push({
        query: userMsg.content,
        answer: assistantMsg.content,
      })
    }
  }
  return out
}

export default function App() {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSend = async (query) => {
    setError(null)
    const userMessage = {
      id: crypto.randomUUID?.() ?? Date.now(),
      role: 'user',
      content: query,
    }
    setMessages((prev) => [...prev, userMessage])
    setLoading(true)

    try {
      const history = buildHistory(messages)
      const data = await ask(query, history)
      const assistantMessage = {
        id: crypto.randomUUID?.() ?? Date.now() + 1,
        role: 'assistant',
        content: data.answer ?? '',
        sources: data.sources ?? [],
        confidence: data.confidence_score ?? 0,
      }
      setMessages((prev) => [...prev, assistantMessage])
    } catch (e) {
      setError(e?.message || 'Something went wrong.')
      const errMessage = {
        id: crypto.randomUUID?.() ?? Date.now() + 1,
        role: 'assistant',
        content: `Error: ${e?.message || 'Request failed.'}`,
        sources: [],
        confidence: 0,
      }
      setMessages((prev) => [...prev, errMessage])
    } finally {
      setLoading(false)
    }
  }

  const handleNewChat = () => {
    setMessages([])
    setError(null)
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="brand-title">
          <h1>Lex<span>AI</span></h1>
          <p className="app-header__subtitle">
            Advanced Intelligence for Legal Clarity
          </p>
        </div>
        <button
          type="button"
          className="app-header__new-chat"
          onClick={handleNewChat}
          disabled={loading}
        >
          <span className="icon">↺</span> New Session
        </button>
      </header>

      <main className="app-main">
        <div className="chat">
          {messages.length === 0 && (
            <div className="chat-welcome">
              <div className="welcome-icon">⚕️</div>
              <h2>Legal Advisor <span>v2.0</span></h2>
              <p>Explore the Indian Constitution, IPC, and private legal documents with precision. Get grounded answers backed by reliable sources.</p>
            </div>
          )}
          <div className="chat-messages">
            {messages.map((msg) => (
              <ChatMessage
                key={msg.id}
                role={msg.role}
                content={msg.content}
                sources={msg.sources}
                confidence={msg.confidence}
              />
            ))}
            {loading && (
              <div className="chat-message chat-message--assistant">
                <div className="chat-message__bubble chat-message__bubble--loading">
                  <div className="spinner" />
                  Analyzing Legal Context…
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <div className="chat-input-wrap">
            {error && (
              <div className="chat-error" role="alert">
                <span className="icon">⚠️</span> {error}
              </div>
            )}
            <ChatInput onSend={handleSend} loading={loading} />
          </div>
        </div>
      </main>

      <footer className="app-footer">
        © {new Date().getFullYear()} LexAI Intelligence. All responses are grounded in legal documentation.
      </footer>
    </div>

  )
}
