import { useEffect, useState } from 'react'
import { listDocuments, deleteDocument, uploadFiles } from '../api'

export default function useDocuments() {
  const [docs, setDocs] = useState([])
  const [fileList, setFileList] = useState([])

  useEffect(() => {
    refreshDocs()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  async function refreshDocs() {
    const res = await listDocuments()
    const newDocs = res.documents || []
    setDocs(newDocs)
  }

  async function handleDelete(name) {
    await deleteDocument(name)
    await refreshDocs()
  }

  function handleFiles(e) {
    setFileList(Array.from(e.target.files))
  }

  async function handleUpload() {
    if (fileList.length === 0) return alert('Select files first')
    try {
      const resp = await uploadFiles(fileList)
      const msg = [
        resp?.message,
        resp?.chunks_created != null ? `chunks_created: ${resp.chunks_created}` : null,
      ]
        .filter(Boolean)
        .join('\n')
      alert(msg || JSON.stringify(resp))
      setFileList([])
      await refreshDocs()
    } catch (e) {
      alert(String(e?.message || e))
    }
  }

  return {
    docs,
    fileList,
    setFileList,
    refreshDocs,
    handleDelete,
    handleFiles,
    handleUpload,
  }
}

