import React from 'react'

function formatTime(ts) {
  try {
    const d = new Date(ts)
    return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
  } catch {
    return ''
  }
}

export default function ChatMessage({
  role,
  text,
  createdAt,
  onEdit,
  onRegenerate,
  isEditing,
  onCopy,
}) {
  const isUser = role === 'user'
  const cls = isUser ? 'bubble user' : role === 'assistant' ? 'bubble assistant' : 'bubble system'
  const label = isUser ? 'You' : role === 'assistant' ? 'Assistant' : 'System'

  return (
    <div className="chat-row">
      <div className={cls}>
        <div className="bubble-meta">
          <div className="bubble-label">{label}</div>
          {role === 'assistant' && (
            <div className="bubble-meta-actions">
              <span className="bubble-time">{formatTime(createdAt)}</span>
              <button className="icon-btn" onClick={() => onCopy?.(text)} title="Copy">
                {/* Copy */}⎘
              </button>
            </div>
          )}
          {isUser && (
            <div className="bubble-meta-actions">
              <span className="bubble-time">{formatTime(createdAt)}</span>
              <button className="icon-btn" onClick={() => onEdit?.(text)} disabled={!!isEditing}>
                {/* Edit */}✎
              </button>
              <button className="icon-btn" onClick={() => onRegenerate?.()} disabled={!!isEditing}>
                {/* Regenerate */}⟳
              </button>
            </div>
          )}
        </div>

        <div className="bubble-text">{text}</div>
      </div>
    </div>
  )
}

