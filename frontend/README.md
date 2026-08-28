React frontend for the RAG Chat Platform

This lightweight React (Vite) frontend talks to the existing FastAPI backend at `http://127.0.0.1:8000`.

Requirements
- Node.js + npm or yarn
- Backend running (see project root instructions)

Quick start

1. From `rag-chat-platform/frontend` install dependencies:

```bash
npm install
```

2. Start dev server:

```bash
npm run dev
```

The app will open on http://localhost:5173 (or the port shown by Vite). Keep the backend running on port 8000.

Notes
- This frontend intentionally does not modify existing backend code; it consumes the same HTTP endpoints the Streamlit app used.
- To build a production bundle, run `npm run build` and serve the `dist/` output.
