# Leak Alert Crew

A team of AI agents that finds exposed secrets in GitHub repositories, suggests fixes and remembers your feedback.

## Status

Phase 3: the app scans public GitHub repositories with its own rules and with Gitleaks, and explains each finding (with Google Gemini when a key is set). Meko memory is not connected yet. The five agents and shared memory are planned.

## Folders

- `frontend/` - React app (Vite)
- `backend/` - Python API (FastAPI) and the scanner

## Run the frontend

```
cd frontend
npm install
npm run dev
```

## Run the backend

```
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn main:app --reload --env-file .env
```

Before the last command, copy `.env.example` to `.env`. Both extras are optional:

- Gitleaks: `winget install Gitleaks.Gitleaks`, then open a new terminal.
- AI explanations: put a key from https://aistudio.google.com/apikey in `GEMINI_API_KEY`. On the free tier, Google may use what is sent to improve its products.

Run the backend and the frontend in two separate terminals.

## Tests

```
cd backend
.venv\Scripts\python -m unittest
```
