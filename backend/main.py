import time
from collections import defaultdict, deque

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from scanner import ScanError, scan_repo

app = FastAPI(title="Leak Alert Crew API")

LIMIT, WINDOW = 10, 60  # scans per minute for each caller
recent = defaultdict(deque)


class ScanRequest(BaseModel):
    url: str = Field(max_length=200)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/scan")
def scan(body: ScanRequest, request: Request):
    now = time.monotonic()
    calls = recent[request.client.host]
    while calls and now - calls[0] > WINDOW:
        calls.popleft()
    if len(calls) >= LIMIT:
        raise HTTPException(429, "Too many scans. Wait a minute and try again.")
    calls.append(now)
    try:
        return scan_repo(body.url)
    except ScanError as error:
        raise HTTPException(400, str(error)) from error
