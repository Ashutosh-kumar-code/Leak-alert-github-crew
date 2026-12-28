"""Remember false alarms in Meko, so every agent and browser shares them.

Used only when MEKO_API_KEY and MEKO_DATAPACK_ID are set. A record holds the
repository name and a finding id, never a secret or file contents.
"""
import asyncio
import json
import logging
import os
import re

import httpx2
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

log = logging.getLogger(__name__)

URL = "https://mcp.mekodata.ai/mcp"
AGENT_ID = "leak-alert-crew:memory"
MARKER = "LEAKALERT_FALSE_ALARM"
RECORD = re.compile(MARKER + r" repo=(\S+) finding=([0-9a-f]{12})\b")
MAX_PAGES = 10


class MemoryUnavailable(Exception):
    pass


def enabled():
    return bool(os.environ.get("MEKO_API_KEY") and os.environ.get("MEKO_DATAPACK_ID"))


async def _call(session, tool, **arguments):
    arguments = {"agent_id": AGENT_ID, "datapack_id": os.environ["MEKO_DATAPACK_ID"], **arguments}
    result = await session.call_tool(tool, arguments)
    text = "".join(getattr(part, "text", "") for part in result.content)
    if getattr(result, "is_error", False):
        raise MemoryUnavailable(f"{tool} failed")
    reply = json.loads(text)
    if isinstance(reply, dict) and reply.get("error"):
        raise MemoryUnavailable(f"{tool} failed")
    return reply


async def _records(session, conversation):
    """Return (memory id, repo, finding id) for every false alarm stored."""
    found = []
    for page in range(1, MAX_PAGES + 1):
        reply = await _call(session, "memory_get_all", conversation_id=conversation, page=page, page_size=100)
        rows = reply.get("results", reply.get("memories"))
        if rows is None:
            raise MemoryUnavailable("unexpected reply from memory_get_all")
        for row in rows:
            match = RECORD.search(row.get("memory") or row.get("text") or "")
            if match:
                found.append((row.get("id"), match.group(1), match.group(2)))
        if len(rows) < 100:
            break
    return found


async def _session(work):
    headers = {"Authorization": f"Bearer {os.environ['MEKO_API_KEY']}", "User-Agent": "leak-alert-crew/1.0"}
    url = os.environ.get("MEKO_MCP_URL") or URL
    async with httpx2.AsyncClient(headers=headers, timeout=20) as client:
        async with streamable_http_client(url, http_client=client) as streams:
            async with ClientSession(streams[0], streams[1]) as session:
                await session.initialize()
                # The same session_id reconnects to the same conversation every time.
                convo = await _call(session, "conversation_create", session_id="leak-alert-crew",
                                    title="Leak Alert Crew")
                return await work(session, convo["id"])


def _run(work):
    try:
        return asyncio.run(asyncio.wait_for(_session(work), 30))
    except Exception as error:  # memory must never break a scan
        log.warning("Meko request failed: %s", type(error).__name__)
        raise MemoryUnavailable("Could not reach shared memory.") from error


def false_alarms(repo):
    async def work(session, conversation):
        return {finding for _, name, finding in await _records(session, conversation) if name == repo}

    return _run(work)


def set_false_alarm(repo, finding, value):
    async def work(session, conversation):
        matches = [row for row in await _records(session, conversation) if row[1:] == (repo, finding)]
        if value and not matches:
            await _call(session, "memory_add", conversation_id=conversation,
                        text=f"{MARKER} repo={repo} finding={finding} : a person marked this as a false alarm.")
        elif not value:
            for memory_id, _, _ in matches:
                await _call(session, "memory_delete_by_id", conversation_id=conversation, memory_id=memory_id)

    _run(work)


def recall(report):
    """Mark the findings a person has already dismissed."""
    report["memory"] = "browser"
    if not enabled():
        return
    try:
        known = false_alarms(report["repo"])
    except MemoryUnavailable:
        report["memory"] = "unavailable"
        return
    report["memory"] = "meko"
    for item in report["findings"]:
        item["falseAlarm"] = item["id"] in known
