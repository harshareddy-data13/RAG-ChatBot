const API_URL = 'http://127.0.0.1:8000'

export async function listDocuments() {
  const resp = await fetch(`${API_URL}/documents`)
  return resp.ok ? resp.json() : { documents: [] }
}

export async function deleteDocument(filename) {
  const resp = await fetch(`${API_URL}/delete`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ filename })
  })
  const data = await resp.json().catch(() => ({}))
  if (!resp.ok) {
    const error = new Error(data?.detail || `Error (HTTP ${resp.status})`)
    error.response = { status: resp.status, data }
    throw error
  }
  return data
}

export async function uploadFiles(files) {
  const form = new FormData()
  for (const f of files) form.append('files', f, f.name)
  const resp = await fetch(`${API_URL}/upload`, { method: 'POST', body: form })
  const data = await resp.json().catch(() => ({}))
  if (!resp.ok) {
    throw new Error(data?.detail || `Upload failed (HTTP ${resp.status})`)
  }
  return data
}

export async function askQuestion(question, chat_id = 'default') {
  const resp = await fetch(`${API_URL}/ask`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, chat_id })
  })
  const data = await resp.json()
  if (!resp.ok) {
    const error = new Error(data?.detail || `Error (HTTP ${resp.status})`)
    error.response = { status: resp.status, data }
    throw error
  }
  return data
}


export async function getSummary() {
  const resp = await fetch(`${API_URL}/summary`)
  const data = await resp.json()
  if (!resp.ok) {
    const error = new Error(data?.detail || `Error (HTTP ${resp.status})`)
    error.response = { status: resp.status, data }
    throw error
  }
  return data
}

export async function compareDocuments() {
  const resp = await fetch(`${API_URL}/compare`)
  const data = await resp.json()
  if (!resp.ok) {
    const error = new Error(data?.detail || `Error (HTTP ${resp.status})`)
    error.response = { status: resp.status, data }
    throw error
  }
  return data
}

export async function extractCompare(payload) {
  const resp = await fetch(`${API_URL}/extract_compare`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  })
  const data = await resp.json().catch(() => ({}))
  if (!resp.ok) {
    const error = new Error(data?.detail || `Error (HTTP ${resp.status})`)
    error.response = { status: resp.status, data }
    throw error
  }
  return data
}
