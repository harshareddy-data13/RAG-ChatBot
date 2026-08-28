import { useRef, useState } from 'react'
import { askQuestion } from '../api'

export default function useChat() {

  // =====================================================
  // CHAT STATE
  // =====================================================

  const [messages, setMessages] = useState([])
  const [question, setQuestion] = useState('')
  const [chatId, setChatId] = useState('default')

  // =====================================================
  // EDIT / REGENERATE
  // =====================================================

  const [editingIndex, setEditingIndex] = useState(null)
  const [editDraft, setEditDraft] = useState('')
  const [isRegenerating, setIsRegenerating] = useState(false)

  // =====================================================
  // LOADING STATE
  // =====================================================

  const [loading, setLoading] = useState(false)

  // =====================================================
  // CHAT SCROLL REF
  // =====================================================

  const chatRef = useRef(null)

  // =====================================================
  // TIMESTAMP
  // =====================================================

  function nowTs() {
    return Date.now()
  }

  // =====================================================
  // COPY MESSAGE
  // =====================================================

  function handleCopy(text) {
    if (!text) return
    navigator.clipboard?.writeText?.(text)
  }

  // =====================================================
  // SAFE RESPONSE PARSER
  // =====================================================

  function safeResponseText(resp) {
    // Handle object responses safely
    if (typeof resp === 'object' && resp !== null) {
      return resp?.answer || resp?.detail || JSON.stringify(resp, null, 2)
    }

    // Handle string responses
    return String(resp || '')
  }

  // =====================================================
  // SAFE ERROR PARSER
  // =====================================================

  function safeErrorText(error) {
    const detail = error?.response?.data?.detail
    const payload = error?.response?.data

    const fallback = error?.message || String(error)

    return detail || (payload ? JSON.stringify(payload, null, 2) : fallback) || 'Something went wrong'
  }

  // =====================================================
  // RELATED TEXT BUILDER
  // =====================================================

  // Backend extracts related links/references/figures into resp.related.
  function relatedExtraTextFromResp(resp) {
    const related = resp?.related
    if (!related) return ''

    const parts = []

    if (related?.figures?.length) {
      parts.push(related.figures.join('\n'))
    }

    if (related?.references?.length) {
      parts.push('References:\n' + related.references.join('\n'))
    }

    if (related?.related_links?.length) {
      parts.push(
        'Related Links:\n' +
          related.related_links
            .map((l) => (l?.text ? `${l.text}: ${l.url}` : l?.url))
            .filter(Boolean)
            .join('\n')
      )
    }

    return parts.filter(Boolean).join('\n\n')
  }

  // =====================================================
  // REGENERATE ANSWER
  // =====================================================

  async function regenerateForPair(userIndex, userText) {

    if (isRegenerating) return

    setIsRegenerating(true)
    setLoading(true)

    const startedAt = nowTs()

    // Clear assistant response temporarily
    setMessages((m) => {
      const next = [...m]
      const assistantIndex = userIndex + 1

      if (next[assistantIndex]?.role === 'assistant') {
        next[assistantIndex] = {
          ...next[assistantIndex],
          text: '',
          createdAt: startedAt,
        }
      }

      return next
    })

    try {
      const resp = await askQuestion(userText, chatId)
      const assistantText = safeResponseText(resp)
      const extra = relatedExtraTextFromResp(resp)

      setMessages((m) => {
        const next = [...m]
        const assistantIndex = userIndex + 1

        if (next[assistantIndex]?.role === 'assistant') {
          next[assistantIndex] = {
            ...next[assistantIndex],
            text: extra ? `${assistantText}\n\n${extra}` : assistantText,
          }
        }

        return next
      })

    } catch (e) {
      const text = safeErrorText(e)
      setMessages((m) => {
        const next = [...m]
        const assistantIndex = userIndex + 1

        if (next[assistantIndex]?.role === 'assistant') {
          next[assistantIndex] = {
            ...next[assistantIndex],
            text,
          }
        }

        return next
      })

    } finally {
      setIsRegenerating(false)
      setLoading(false)

      setTimeout(() => {
        chatRef.current?.scrollIntoView({
          behavior: 'smooth',
          block: 'end',
        })
      }, 50)
    }
  }

  // =====================================================
  // ASK QUESTION
  // =====================================================

  async function handleAsk(forcedText = null) {

    const textToSend = forcedText != null ? forcedText : question
    const trimmed = String(textToSend || '').trim()
    if (!trimmed) return

    const userIndex = messages.length
    const userText = trimmed

    setQuestion('')
    setLoading(true)

    const now = nowTs()

    // Add user + empty assistant message
    setMessages((m) => [
      ...m,
      {
        role: 'user',
        text: userText,
        createdAt: now,
      },
      {
        role: 'assistant',
        text: '',
        createdAt: now,
      },
    ])

    try {
      const resp = await askQuestion(userText, chatId)
      const assistantText = safeResponseText(resp)
      const extra = relatedExtraTextFromResp(resp)

      setMessages((m) => {
        const next = [...m]
        const assistantIndex = userIndex + 1

        if (next[assistantIndex]?.role === 'assistant') {
          next[assistantIndex] = {
            ...next[assistantIndex],
            text: extra ? `${assistantText}\n\n${extra}` : assistantText,
          }
        }

        return next
      })

    } catch (e) {
      console.error('askQuestion failed', e)
      const text = safeErrorText(e)

      setMessages((m) => {
        const next = [...m]
        const assistantIndex = userIndex + 1

        if (next[assistantIndex]?.role === 'assistant') {
          next[assistantIndex] = {
            ...next[assistantIndex],
            text,
          }
        }

        return next
      })

    } finally {
      setLoading(false)

      setTimeout(() => {
        chatRef.current?.scrollIntoView({
          behavior: 'smooth',
          block: 'end',
        })
      }, 50)
    }
  }

  // =====================================================
  // START EDITING MESSAGE
  // =====================================================

  function startEditUserMessage(index, text) {
    if (isRegenerating) return
    setEditingIndex(index)
    setEditDraft(text || '')
  }

  // =====================================================
  // SAVE EDIT + REGENERATE
  // =====================================================

  async function saveEditAndRegenerate() {
    if (editingIndex == null) return

    const newText = editDraft.trim()
    if (!newText) return

    const idx = editingIndex

    setMessages((m) => {
      const next = [...m]
      next[idx] = {
        ...next[idx],
        text: newText,
        createdAt: nowTs(),
      }
      return next
    })

    setEditingIndex(null)
    setEditDraft('')

    await regenerateForPair(idx, newText)
  }

  // =====================================================
  // REGENERATE FROM BUTTON
  // =====================================================

  function onRegenerateForUserPair(index) {
    if (!messages[index] || messages[index].role !== 'user') return
    regenerateForPair(index, messages[index].text)
  }

  // =====================================================
  // RETURN HOOK DATA
  // =====================================================

  return {
    // Chat state
    messages,
    setMessages,

    question,
    setQuestion,

    chatId,

    loading,

    // Edit state
    editingIndex,
    editDraft,

    setEditDraft,
    setEditingIndex,

    isRegenerating,

    // Scroll ref
    chatRef,

    // Actions
    handleAsk,
    handleCopy,

    startEditUserMessage,

    saveEditAndRegenerate,

    onRegenerateForUserPair,
  }
}

