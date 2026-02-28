export default function ResponseCard({ answer, confidence_score, error }) {
    if (error) {
        return (
            <div className="response-card">
                <p className="error" role="alert">
                    {error}
                </p>
            </div>
        )
    }

    if (answer == null || answer === '') {
        return (
            <div className="response-card">
                <p className="answer" style={{ color: 'var(--color-ink-muted)' }}>Ask a legal question above. Your answer and sources will appear here.</p>
            </div>
        )
    }

    return (
        <div className="response-card">
            <div className="answer">{answer}</div>
            {confidence_score != null && (
                <p className="confidence">
                    <strong>Confidence:</strong> {(confidence_score * 100).toFixed(1)}%
                </p>
            )}
        </div>
    )
}
