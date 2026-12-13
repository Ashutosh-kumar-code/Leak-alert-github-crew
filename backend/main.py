from fastapi import FastAPI

app = FastAPI(title="Leak Alert Crew API")


@app.get("/health")
def health():
    return {"status": "ok"}
