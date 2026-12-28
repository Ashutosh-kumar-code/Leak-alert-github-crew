import os
import unittest
from unittest import mock

import agents

SECRET = "AKIA****WZ"


def report():
    return {"repo": "a/b", "filesScanned": 1, "findings": [
        {"id": "0123456789ab", "type": "Possible secret", "file": "a.py", "line": 1,
         "risk": "Low", "secret": SECRET, "fix": "rule fix"}]}


def fake_ai(approved, risk="High"):
    def answer(prompt, items, shape):
        self_check = str(items)
        assert SECRET not in self_check, "the secret must never be sent"
        if prompt.startswith("You are the threat analyst"):
            return {0: {"explanation": "ai why", "risk": risk}}
        if prompt.startswith("You are the fixer"):
            return {0: {"fix": "ai fix"}}
        return {0: {"approved": approved, "reason": "checked"}}
    return answer


@mock.patch.dict(os.environ, {"GEMINI_API_KEY": "test"}, clear=True)
class AgentTests(unittest.TestCase):
    def run_crew(self, answer):
        result = report()
        with mock.patch.object(agents, "ask_gemini", side_effect=answer):
            agents.run(result)
        return result, result["findings"][0]

    def test_approved_text_is_shown(self):
        result, found = self.run_crew(fake_ai(True))
        self.assertEqual((found["why"], found["fix"], found["risk"]), ("ai why", "ai fix", "High"))
        self.assertEqual(result["grade"], "C")
        self.assertEqual([a["name"] for a in result["crew"]],
                         ["Scanner", "Memory", "Analyst", "Fixer", "Auditor"])

    def test_rejected_text_is_dropped(self):
        _, found = self.run_crew(fake_ai(False))
        self.assertEqual((found["fix"], found["risk"], found["review"]), ("rule fix", "Low", "rejected"))
        self.assertFalse(found["whyByAi"])

    def test_no_ai_text_when_auditor_fails(self):
        working = fake_ai(True)

        def answer(prompt, items, shape):
            if prompt.startswith("You are the auditor"):
                raise OSError
            return working(prompt, items, shape)

        _, found = self.run_crew(answer)
        self.assertEqual((found["fix"], found["review"]), ("rule fix", "not reviewed"))

    def test_risk_is_never_lowered(self):
        result = report()
        result["findings"][0]["risk"] = "High"
        with mock.patch.object(agents, "ask_gemini", side_effect=fake_ai(True, risk="Low")):
            agents.run(result)
        self.assertEqual(result["findings"][0]["risk"], "High")

    def test_dismissed_findings_are_not_sent(self):
        def recall(result):
            result["memory"] = "meko"
            result["findings"][0]["falseAlarm"] = True

        with mock.patch.object(agents.memory, "recall", recall), \
                mock.patch.object(agents, "ask_gemini") as ai:
            agents.run(report())
        ai.assert_not_called()


if __name__ == "__main__":
    unittest.main()
