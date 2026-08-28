import React from 'react'

export default function ExtractCompareView({
  docs,
  extractBlocks,
  updateBlock,
  addExtractBlock,
  removeExtractBlock,
  validationPrompt,
  setValidationPrompt,
  runExtractCompare,
  extractLoading,
  comparison,
  extractionsPreview,
}) {
  return (
    <div className="card">
      <div className="card-header">
        <div>
          <h2 className="card-title">Prompt-based Extraction</h2>
          <p className="card-subtitle">Select sources, define extraction prompts, then validate & compare results.</p>
        </div>
      </div>

      <div className="extract-grid">
        {extractBlocks.map((b, i) => (
          <div key={i} className="extract-card">
            <div className="extract-card-top">
              <div className="pill">Block {i + 1}</div>
            </div>

            <label className="field-label">Source document</label>
            <select
              className="field-input"
              value={b.source}
              onChange={(e) => updateBlock(i, 'source', e.target.value)}
            >
              <option value="">Select document</option>
              {docs.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>

            <label className="field-label">Extraction prompt</label>
            <textarea
              className="field-textarea"
              placeholder="e.g. Extract the responsibilities listed in the job description"
              value={b.prompt}
              onChange={(e) => updateBlock(i, 'prompt', e.target.value)}
            />
          </div>
        ))}
      </div>

      <div className="divider" />

      <div className="validation-section">
        <label className="field-label">Validation prompt</label>
        <textarea
          className="field-textarea"
          placeholder="e.g. Check whether the extractions agree and highlight contradictions"
          value={validationPrompt}
          onChange={(e) => setValidationPrompt(e.target.value)}
        />
      </div>

      <div className="run-row">
        <button className="btn btn-primary" onClick={runExtractCompare} disabled={extractLoading}>
          {extractLoading ? 'Running…' : 'Run Extraction & Compare'}
        </button>
      </div>

      <div className="results-section">
        <h3 className="results-title">Extracted results</h3>
        {extractionsPreview ? (
          <div className="extractions-list">
            {extractionsPreview.map((item, idx) => (
              <div key={idx} className="extraction-row">
                <div className="extraction-meta">
                  <div className="extraction-pill">{item.source}</div>
                  <div className="extraction-prompt">{item.prompt}</div>
                </div>
                <pre className="extraction-pre">{item.result}</pre>
              </div>
            ))}
          </div>
        ) : (
          <div className="empty-state">Run extraction to see extracted results here.</div>
        )}
      </div>

      <div className="results-section">
        <h3 className="results-title">Comparison results</h3>
        <pre className="results-pre">{comparison}</pre>
      </div>
    </div>
  )
}

