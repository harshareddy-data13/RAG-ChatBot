import React, { useState } from 'react'
import { getSummary, compareDocuments, extractCompare } from './api'

import useDocuments from './hooks/useDocuments'
import useChat from './hooks/useChat'
import useExtraction from './hooks/useExtraction'

import ChatInput from './components/ChatInput'
import UploadView from './views/UploadView'
import AskView from './views/AskView'
import SummaryView from './views/SummaryView'
import CompareView from './views/CompareView'
import ExtractCompareView from './views/ExtractCompareView'

export default function App() {
  const [tab, setTab] = useState('Upload')

  const { docs, fileList, handleFiles, handleUpload, handleDelete } = useDocuments()

  const {
    messages,
    question,
    setQuestion,
    chatRef,
    editingIndex,
    editDraft,
    setEditDraft,
    isRegenerating,
    handleAsk,
    handleCopy,
    startEditUserMessage,
    saveEditAndRegenerate,
    onRegenerateForUserPair,
    setMessages,
  } = useChat()



  const [summary, setSummary] = useState('')
  const [comparison, setComparison] = useState('')

  const {
    extractBlocks,
    updateBlock,
    addExtractBlock,
    removeExtractBlock,
    validationPrompt,
    setValidationPrompt,
    extractionsPreview,
    extractLoading,
    runExtractCompare,
  } = useExtraction({ docs })

  async function handleSummary() {
    const res = await getSummary()
    setSummary(res.summary || JSON.stringify(res))
  }

  async function handleCompare() {
    const res = await compareDocuments()
    setComparison(res.comparison || JSON.stringify(res))
  }

  return (
    <div className="container">
      <header>
        <h1>RAG Chat</h1>
        <nav>
          {['Upload', 'Upload & Ask', 'Ask Questions', 'Summarize', 'Compare Documents', 'Extract & Compare'].map((t) => (
            <button key={t} className={t === tab ? 'active' : ''} onClick={() => setTab(t)}>
              {t}
            </button>
          ))}
        </nav>
      </header>

      <main>
        <aside className="sidebar">
          <h3>Documents</h3>
          <div className="doc-list">
            {docs.length === 0 ? (
              <div className="doc-item">No documents</div>
            ) : (
              docs.map((d) => (
                <div className="doc-item" key={d}>
                  <span style={{ overflow: 'hidden', textOverflow: 'ellipsis' }}>{d}</span>
                  <button onClick={() => handleDelete(d)}>Delete</button>
                </div>
              ))
            )}
          </div>
        </aside>

        <section className="panel">
          <div className="controls">
            {tab === 'Extract & Compare' && (
              <>
                <button className="btn" onClick={addExtractBlock}>
                  Add block
                </button>
                <button className="btn btn-ghost" onClick={removeExtractBlock}>
                  Remove
                </button>
              </>
            )}
          </div>


          <div className="chat-area">
            {tab === 'Upload' && (
              <UploadView fileList={fileList} setFileList={() => {}} handleFiles={handleFiles} handleUpload={handleUpload} />
            )}

            {(tab === 'Upload & Ask' || tab === 'Ask Questions') && (
              <AskView
                messages={messages}
                question={question}
                setQuestion={setQuestion}
                chatRef={chatRef}
                editingIndex={editingIndex}
                editDraft={editDraft}
                setEditDraft={setEditDraft}
                isRegenerating={isRegenerating}
                onCopy={handleCopy}
                onEdit={(idx, t) => startEditUserMessage(idx, t)}

                onRegenerateForUserPair={onRegenerateForUserPair}
                onSend={handleAsk}
                onSaveEditAndRegenerate={saveEditAndRegenerate}
                onCancelEdit={() => {
                  setEditDraft('')
                }}
                showChatInput={false}
                placeholder="Ask anything about the uploaded documents..."
              />
            )}

            {tab === 'Summarize' && <SummaryView summary={summary} onGenerate={handleSummary} />}

            {tab === 'Compare Documents' && <CompareView comparison={comparison} onCompare={handleCompare} docs={docs} />}

            {tab === 'Extract & Compare' && (
              <ExtractCompareView
                docs={docs}
                extractBlocks={extractBlocks}
                updateBlock={updateBlock}
                addExtractBlock={addExtractBlock}
                removeExtractBlock={removeExtractBlock}
                validationPrompt={validationPrompt}
                setValidationPrompt={setValidationPrompt}
                runExtractCompare={() =>
                  runExtractCompare({
                    appendToChatMessages: () => {},
                    setComparison,
                    setMessages,
                  })
                }

                extractLoading={extractLoading}
                comparison={comparison}
                extractionsPreview={extractionsPreview}
              />
            )}
          </div>

            {tab === 'Upload & Ask' && (
              <ChatInput value={question} onChange={setQuestion} onSend={handleAsk} placeholder="Ask anything about the uploaded documents..." />
            )}
            {tab === 'Ask Questions' && (
              <ChatInput value={question} onChange={setQuestion} onSend={handleAsk} placeholder="Ask about existing documents..." />
            )}
        </section>
      </main>

      <footer>
        <small>Uses backend at http://127.0.0.1:8000 — keep backend running.</small>
      </footer>
    </div>
  )
}

