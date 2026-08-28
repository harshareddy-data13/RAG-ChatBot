import { useEffect, useMemo, useState } from 'react'
import { extractCompare } from '../api'

export default function useExtraction({ docs }) {
  const [extractBlocks, setExtractBlocks] = useState([{ source: '', prompt: '' }])
  const [validationPrompt, setValidationPrompt] = useState('')
  const [extractionsPreview, setExtractionsPreview] = useState(null)
  const [extractLoading, setExtractLoading] = useState(false)

  // When docs list becomes available, ensure each block has a valid source.
  useEffect(() => {
    setExtractBlocks((b) => {
      if (!docs?.length) return b
      return b.map((block, idx) => {
        const hasSource = !!block.source
        if (hasSource) return block
        const defaultSource = docs[Math.min(idx, docs.length - 1)]
        return { ...block, source: defaultSource }
      })
    })
  }, [docs])

  const missing = useMemo(() => extractBlocks.some((bl) => !bl.prompt || !bl.source), [extractBlocks])

  return {
    extractBlocks,
    setExtractBlocks,
    validationPrompt,
    setValidationPrompt,
    extractionsPreview,
    setExtractionsPreview,
    extractLoading,
    setExtractLoading,

    missing,

    addExtractBlock: () => setExtractBlocks((b) => [...b, { source: docs?.[0] || '', prompt: '' }]),
    removeExtractBlock: () => setExtractBlocks((b) => (b.length > 1 ? b.slice(0, -1) : b)),
    updateBlock: (idx, key, val) => {
      setExtractBlocks((b) => {
        const copy = [...b]
        copy[idx] = { ...copy[idx], [key]: val }
        return copy
      })
    },

    runExtractCompare: async ({ appendToChatMessages, setComparison, setMessages }) => {

      if (missing) return alert('Fill source and prompt for all blocks')
      if (!validationPrompt.trim()) return alert('Enter validation prompt')

      try {
        setExtractLoading(true)
        setComparison('')
        setExtractionsPreview(null)

        const payload = { blocks: extractBlocks, validation_prompt: validationPrompt }
        const res = await extractCompare(payload)

        setComparison(res.comparison || '')
        if (res.extractions) {
          setExtractionsPreview(res.extractions)

          // Preserve original behavior: show extractions in chat transcript.
          // Prefer explicit setter if provided.
          if (typeof setMessages === 'function') {
            setMessages((m) => [...m, { role: 'system', text: JSON.stringify(res.extractions, null, 2) }])
          } else {
            appendToChatMessages?.({ role: 'system', text: JSON.stringify(res.extractions, null, 2) })
          }
        }
      } catch (e) {
        setComparison(String(e?.message || e))
        setExtractionsPreview(null)
      } finally {
        setExtractLoading(false)
      }
    },

  }
}

