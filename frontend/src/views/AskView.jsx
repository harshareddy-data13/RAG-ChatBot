import React from 'react'
import ChatInput from '../components/ChatInput'
import ChatMessage from '../components/ChatMessage'

export default function AskView({
  messages,
  question,
  setQuestion,
  chatRef,
  editingIndex,
  editDraft,
  setEditDraft,
  isRegenerating,
  onCopy,
  onEdit,
  onRegenerateForUserPair,
  onSend,
  onSaveEditAndRegenerate,
  onCancelEdit,
  showChatInput,
  placeholder,
}) {
  return (
    <>
      <div>
        {messages.map((m, i) => (
          <ChatMessage
            key={i}
            role={m.role}

            text={m.text}
            createdAt={m.createdAt}
            isEditing={editingIndex === i}
            onCopy={onCopy}
            onEdit={(t) => onEdit(i, t)}
            onRegenerate={() => onRegenerateForUserPair(i)}
          />

        ))}

        {editingIndex != null && (
          <div className="edit-bar">
            <textarea
              className="edit-textarea"
              value={editDraft}
              onChange={(e) => setEditDraft(e.target.value)}
            />
            <div className="edit-actions">
              <button className="btn btn-primary" onClick={onSaveEditAndRegenerate}>
                Save & Regenerate
              </button>
              <button className="btn btn-ghost" onClick={onCancelEdit}>
                Cancel
              </button>
            </div>
          </div>
        )}

        <div ref={chatRef} />
      </div>

      {showChatInput && (
        <ChatInput value={question} onChange={setQuestion} onSend={onSend} placeholder={placeholder} />
      )}
    </>
  )
}

