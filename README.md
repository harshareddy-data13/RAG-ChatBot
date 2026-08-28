# rag-chat-platform

## Structure
- `backend/`: FastAPI backend
 - `frontend/`: React (Vite) frontend

## Run
### Backend
```bash
# activate venv first
cd rag-chat-platform/backend
python -m venv venv
venv\scripts\activate
pip install -r requirements.txt
uvicorn app:app
cd rag-chat-platform
.\run_backend.ps1
```

### Frontend
```bash
# frontend uses a React + Vite app. From the project root:
cd rag-chat-platform/frontend
npm install
npm run dev
```

