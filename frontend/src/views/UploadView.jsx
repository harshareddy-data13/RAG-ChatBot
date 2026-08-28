import React from 'react'

export default function UploadView({ fileList, setFileList, handleFiles, handleUpload }) {
  return (
    <div>
      <h2>Upload Files</h2>
      <p className="muted">Select files to upload to the backend vector store.</p>
      <div className="controls">
        <input type="file" multiple onChange={handleFiles} />
        <button onClick={handleUpload}>Upload</button>
      </div>
      {/* fileList kept in state; UI uses file input directly */}
    </div>
  )
}

