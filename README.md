# CogniX
**Intelligence Behind Every Purchase.**

Initial starter with an independently runnable React + TypeScript + Vite frontend and FastAPI backend.

## Structure
```text
CogniX/
├── backend/app/       # FastAPI service
├── backend/.env.example
├── backend/requirements.txt
├── frontend/src/      # React + TypeScript UI
├── frontend/package.json
├── frontend/vite.config.ts
├── .gitignore
└── README.md
```

## Requirements
- Python 3.10+
- Node.js 20+
- npm

## Start backend (Windows PowerShell)
```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```
Backend health: http://127.0.0.1:8000/api/health  
Interactive API docs: http://127.0.0.1:8000/docs

## Start frontend (separate terminal)
```powershell
cd frontend
npm install
npm run dev
```
Open the Vite URL, normally http://localhost:5173.

## Frontend/backend independence
- `frontend/` and `backend/` are separate applications with separate dependencies.
- The frontend calls the backend through `/api`.
- Vite proxies `/api` requests to `http://127.0.0.1:8000`.
- Backend work does not require frontend edits unless the API contract changes.
- Frontend work does not require backend edits unless the API contract changes.
- Run both in separate terminals.

## QuickCommerceAPI
Copy `backend/.env.example` to `backend/.env`, then add your key:
```env
QUICKCOMMERCE_API_KEY=your_key_here
```
Keep the key private. Never put it in frontend code or commit `.env`.

The starter makes no provider calls automatically. We will first verify the credits endpoint and then make a controlled one-product test.

## Current status
This is the project foundation, not the completed product. Search, matching, comparison, alternatives and buying verdicts will be implemented in later modules.
