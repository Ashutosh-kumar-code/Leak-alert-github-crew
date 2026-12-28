import io
import unittest
import zipfile

from scanner import ScanError, parse_repo_url, scan_zip

# Fake secrets are joined at run time so that none appears in this file.
AWS = "AKIA" + "Q7R2M9X4K1P8T3WZ"
AI = "sk-" + "proj-" + "a8Kd93JfLq02MzPx71Vb"
DB_PASSWORD = "Zq8" + "vN2pLm5x"


def repo(files):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, text in files.items():
            archive.writestr(f"demo-main/{name}", text)
    return buffer.getvalue()


class ScannerTests(unittest.TestCase):
    def test_finds_and_masks(self):
        result = scan_zip(repo({
            "config.py": f'KEY = "{AWS}"\nAI_KEY = "{AI}"\n',
            "db.js": f"const url = 'postgres://admin:{DB_PASSWORD}@host/db'\n",
        }))
        self.assertEqual({f["type"] for f in result["findings"]},
                         {"AWS access key", "AI service key", "Database password"})
        for secret in (AWS, AI, DB_PASSWORD):
            self.assertNotIn(secret, str(result))
        self.assertEqual(result["grade"], "D")

    def test_ignores_placeholders_and_dependencies(self):
        result = scan_zip(repo({
            "a.py": 'password = "your_password_here"\ntoken = os.environ["TOKEN"]\n',
            "node_modules/x/index.js": f'k = "{AWS}"',
        }))
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["grade"], "A")

    def test_only_github_addresses(self):
        self.assertEqual(parse_repo_url("https://github.com/octocat/Hello-World.git"),
                         ("octocat", "Hello-World"))
        for bad in ("http://github.com/a/b", "https://evil.com/a/b",
                    "https://github.com/a/..", "https://github.com/a/b/../c"):
            with self.assertRaises(ScanError):
                parse_repo_url(bad)


if __name__ == "__main__":
    unittest.main()
