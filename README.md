# Leak Alert Crew

A team of AI agents that finds exposed secrets in GitHub repositories, suggests fixes and remembers your feedback.

## Status

Phase 5: the app scans public GitHub repositories with its own rules and with Gitleaks, and passes the results through five agents:

1. **Scanner** finds exposed secrets.
2. **Memory** recalls false alarms, so they are not sent to the AI again.
3. **Analyst** explains each risk.
4. **Fixer** suggests the repair.
5. **Auditor** approves or rejects what the Analyst and Fixer wrote.

Analyst, Fixer and Auditor use Google Gemini when a key is set (up to three requests per scan); without one, built-in advice is shown. False alarms are remembered in Meko shared memory when a key is set, and in the browser otherwise. Anyone who can reach the API can mark or unmark a false alarm, so add sign-in before putting it online.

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
- Shared memory: put `MEKO_API_KEY` and `MEKO_DATAPACK_ID` from https://cloud.mekodata.ai in `.env`.
- AI explanations: put a key from https://aistudio.google.com/apikey in `GEMINI_API_KEY`. On the free tier, Google may use what is sent to improve its products.

Run the backend and the frontend in two separate terminals.

## Tests

```
cd backend
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m unittest
```
