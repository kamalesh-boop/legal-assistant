export default function SourceList({ sources }) {
    if (!sources || sources.length === 0) {
        return (
            <div className="source-list">
                <h3>Sources</h3>
                <p style={{ color: 'var(--color-ink-muted)', margin: 0 }}>No sources to display.</p>
            </div>
        )
    }

    return (
        <div className="source-list">
            <h3>Sources</h3>
            <ul>
                {sources.map((src, i) => (
                    <li key={i}>
                        <span className="act">{src.act}</span>
                        {' – '}
                        <span className="section">{src.section}</span>
                        {' · '}
                        <span className="score">
                            {((src.similarity_score ?? 0) * 100).toFixed(0)}% match
                        </span>
                    </li>
                ))}
            </ul>
        </div>
    )
}
