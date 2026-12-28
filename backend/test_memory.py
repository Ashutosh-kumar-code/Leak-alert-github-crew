"""Runs memory.py against a small local stand-in for Meko's MCP server."""
import os
import socket
import threading
import time
import unittest
from unittest import mock

import uvicorn
from fastapi.testclient import TestClient
from mcp.server.mcpserver import MCPServer

import main
import memory

stored = {}
fake = MCPServer("fake-meko")


@fake.tool()
def conversation_create(agent_id: str, datapack_id: str, session_id: str, title: str) -> dict:
    return {"id": "c1"}


@fake.tool()
def memory_add(agent_id: str, datapack_id: str, conversation_id: str, text: str) -> dict:
    stored[f"m{len(stored) + 1}"] = text
    return {"ok": True}


@fake.tool()
def memory_get_all(agent_id: str, datapack_id: str, conversation_id: str, page: int, page_size: int) -> dict:
    return {"results": [{"id": key, "memory": text} for key, text in stored.items()]}


@fake.tool()
def memory_delete_by_id(agent_id: str, datapack_id: str, conversation_id: str, memory_id: str) -> dict:
    del stored[memory_id]
    return {"ok": True}


class MemoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        cls.server = uvicorn.Server(uvicorn.Config(fake.streamable_http_app(), port=port, log_level="critical"))
        cls.thread = threading.Thread(target=cls.server.run, daemon=True)
        cls.thread.start()
        while not cls.server.started:
            time.sleep(0.05)
        cls.env = mock.patch.dict(os.environ, {
            "MEKO_API_KEY": "test", "MEKO_DATAPACK_ID": "test",
            "MEKO_MCP_URL": f"http://127.0.0.1:{port}/mcp"})
        cls.env.start()

    @classmethod
    def tearDownClass(cls):
        cls.env.stop()
        cls.server.should_exit = True
        cls.thread.join(5)

    def test_remember_recall_and_undo(self):
        client = TestClient(main.app)
        body = {"repo": "a/b", "findingId": "0123456789ab", "falseAlarm": True}
        for _ in range(2):  # saving twice must keep one record
            self.assertEqual(client.post("/api/feedback", json=body).status_code, 200)
        self.assertEqual(len(stored), 1)

        report = {"repo": "a/b", "findings": [{"id": "0123456789ab"}, {"id": "ffffffffffff"}]}
        memory.recall(report)
        self.assertEqual(report["memory"], "meko")
        self.assertEqual([f["falseAlarm"] for f in report["findings"]], [True, False])
        self.assertEqual(memory.false_alarms("other/repo"), set())

        client.post("/api/feedback", json={**body, "falseAlarm": False})
        self.assertEqual(stored, {})

    def test_rejects_bad_input(self):
        response = TestClient(main.app).post(
            "/api/feedback", json={"repo": "a/b finding=1", "findingId": "x", "falseAlarm": True})
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
