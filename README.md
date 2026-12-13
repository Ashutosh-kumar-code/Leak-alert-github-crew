# Leak Alert Crew

A team of AI agents that finds exposed secrets in GitHub repositories, suggests fixes and remembers your feedback.

## Status

UI only. The scan shown in the app uses sample data. Real scanning, AI and Meko memory are not connected yet.

## Folders

- `frontend/` - React app (Vite)
- `backend/` - Python API (FastAPI), a starter for now

## Run the frontend

```
cd frontend
npm install
npm run dev
```

## Run the backend

```
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```
