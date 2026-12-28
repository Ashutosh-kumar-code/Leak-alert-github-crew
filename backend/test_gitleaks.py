import unittest

import gitleaks
from scanner import scan_zip
from test_scanner import repo

# Joined at run time so that no token appears in this file.
GITLAB = "glpat-" + "x7Kq2Lm9Rt4Vb8Nc3Wd6"


@unittest.skipUnless(gitleaks.find_binary(), "Gitleaks is not installed")
class GitleaksTests(unittest.TestCase):
    def test_reports_the_right_file_and_line(self):
        result = scan_zip(repo({
            "a.txt": "one\ntwo\nthree\n",
            "b.txt": "no newline at end",
            "deploy.sh": f"echo start\nexport CI={GITLAB}\n",
        }))
        self.assertTrue(result["gitleaks"])
        self.assertEqual([(f["file"], f["line"]) for f in result["findings"]], [("deploy.sh", 2)])
        self.assertNotIn(GITLAB, str(result))


if __name__ == "__main__":
    unittest.main()
