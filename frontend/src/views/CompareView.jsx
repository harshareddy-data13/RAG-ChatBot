import React from 'react'

export default function CompareView({ comparison, onCompare }) {
  return (
    <div>
      <h2>Compare Uploaded Documents</h2>
      <button onClick={onCompare}>Compare</button>
      <pre>{comparison}</pre>
    </div>
  )
}

