import React from 'react'

export default function ChatInput({ value, onChange, onSend, placeholder }) {
  return (
    <div className="chat-input">
      <textarea
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder || 'Send a message...'}
      />
      <div className="chat-input-actions">
        <button onClick={() => onSend(value)} className="send">Send</button>
      </div>

    </div>
  )
}
