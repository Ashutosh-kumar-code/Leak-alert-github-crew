# Leak Alert Crew

A team of AI agents that finds exposed secrets in GitHub repositories, suggests fixes and remembers your feedback.

## Status

Phase 2: the app scans public GitHub repositories with its own pattern and entropy rules. Gitleaks, AI explanations and Meko memory are not connected yet. The five agents and shared memory are planned.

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
.venv\Scripts\python -m uvicorn main:app --reload
```

Run the backend and the frontend in two separate terminals.

## Tests

```
cd backend
.venv\Scripts\python -m unittest
```
