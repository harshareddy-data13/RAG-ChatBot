import React from 'react'

function renderParagraphs(text) {
  if (!text) return null

  // Prefer explicit paragraph breaks, but also tolerate single newlines
  const parts = String(text)
    .split(/\n\s*\n/g) // blank line = paragraph boundary
    .map((p) => p.trim())
    .filter(Boolean)

  if (parts.length <= 1) {
    // Fallback: attempt to split by sentences for nicer readability
    const sentences = String(text)
      .split(/(?<=[.!?])\s+/g)
      .map((s) => s.trim())
      .filter(Boolean)
    return (
      <p className="summary-paragraph">
        {sentences.length ? sentences.join(' ') : text}
      </p>
    )
  }

  return parts.map((p, idx) => (
    <p key={idx} className="summary-paragraph">
      {p}
    </p>
  ))
}

export default function SummaryView({ summary, onGenerate }) {
  return (
    <div>
      <h2>Document Summary</h2>
      <button onClick={onGenerate}>Generate Summary</button>
      <div className="summary-body">{renderParagraphs(summary)}</div>
    </div>
  )
}


