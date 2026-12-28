import os
import unittest
from unittest import mock

import explain


def sample():
    return [{"type": "AWS access key", "file": "a.py", "line": 1, "risk": "High", "secret": "AKIA****WZ"}]


class ExplainTests(unittest.TestCase):
    def test_built_in_without_key(self):
        findings = sample()
        with mock.patch.dict(os.environ, {}, clear=True):
            explain.add_explanations(findings)
        self.assertFalse(findings[0]["whyByAi"])
        self.assertTrue(findings[0]["why"])

    def test_uses_ai_and_never_sends_the_secret(self):
        findings = sample()
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "test"}), \
                mock.patch.object(explain, "ask_gemini", return_value={0: "Rotate it now."}) as ask:
            explain.add_explanations(findings)
        self.assertEqual(findings[0]["why"], "Rotate it now.")
        self.assertTrue(findings[0]["whyByAi"])
        self.assertNotIn("secret", ask.call_args[0][0][0])

    def test_falls_back_when_ai_fails(self):
        findings = sample()
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "test"}), \
                mock.patch.object(explain, "ask_gemini", side_effect=OSError):
            explain.add_explanations(findings)
        self.assertFalse(findings[0]["whyByAi"])


if __name__ == "__main__":
    unittest.main()
