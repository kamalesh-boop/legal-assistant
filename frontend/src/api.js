import axios from 'axios'

const API_BASE = 'http://localhost:8000'

/**
 * Send a legal query to the backend; optional history for follow-up questions.
 * @param {string} query - User's legal question (max 500 chars).
 * @param {Array<{ query: string, answer: string }>} history - Previous Q&A pairs for context.
 * @returns {Promise<{ answer: string, sources: array, confidence_score: number }>}
 */
export async function ask(query, history = []) {
  try {
    const { data } = await axios.post(
      `${API_BASE}/ask`,
      { query, history },
      {
        timeout: 90000,
        headers: { 'Content-Type': 'application/json' },
      }
    )
    return data
  } catch (err) {
    if (axios.isAxiosError(err)) {
      const detail = err.response?.data?.detail
      const message = typeof detail === 'string' ? detail : err.message || 'Request failed.'
      throw new Error(message)
    }
    throw new Error(err?.message || 'Request failed.')
  }
}
