export function relatedToText(related) {
  if (!related) return ''

  const parts = []

  const links = related?.related_links || []
  if (links.length) {
    parts.push(
      'Related Links:\n' +
        links
          .map((l) => {
            if (l?.text) return `${l.text}: ${l.url}`
            return l?.url
          })
          .filter(Boolean)
          .join('\n')
    )
  }

  const refs = related?.references || []
  if (refs.length) {
    parts.push('References:\n' + refs.join('\n'))
  }

  const figs = related?.figures || []
  if (figs.length) {
    parts.push('Figures/Diagrams:\n' + figs.join('\n'))
  }

  return parts.filter(Boolean).join('\n\n')
}

