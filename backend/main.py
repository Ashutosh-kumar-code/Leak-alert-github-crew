import time
from collections import defaultdict, deque

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

import agents
import memory
from scanner import ScanError, scan_repo

app = FastAPI(title="Leak Alert Crew API")

LIMIT, WINDOW = 10, 60  # requests per minute for each caller
recent = defaultdict(deque)


class ScanRequest(BaseModel):
    url: str = Field(max_length=200)


@app.get("/health")
def health():
    return {"status": "ok"}


class Feedback(BaseModel):
    repo: str = Field(max_length=150, pattern=r"^[A-Za-z0-9-]+/[A-Za-z0-9_.-]+$")
    findingId: str = Field(pattern=r"^[0-9a-f]{12}$")
    falseAlarm: bool


def limit(request: Request):
    now = time.monotonic()
    calls = recent[request.client.host]
    while calls and now - calls[0] > WINDOW:
        calls.popleft()
    if len(calls) >= LIMIT:
        raise HTTPException(429, "Too many requests. Wait a minute and try again.")
    calls.append(now)


@app.post("/api/feedback")
def feedback(body: Feedback, request: Request):
    limit(request)
    if not memory.enabled():
        raise HTTPException(503, "Shared memory is not set up.")
    try:
        memory.set_false_alarm(body.repo, body.findingId, body.falseAlarm)
    except memory.MemoryUnavailable as error:
        raise HTTPException(502, str(error)) from error
    return {"saved": True}


@app.post("/api/scan")
def scan(body: ScanRequest, request: Request):
    limit(request)
    try:
        report = scan_repo(body.url)
    except ScanError as error:
        raise HTTPException(400, str(error)) from error
    agents.run(report)
    return report
