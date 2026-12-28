"""Run Gitleaks, if it is installed, over text held in memory."""
import json
import logging
import os
import shutil
import subprocess

log = logging.getLogger(__name__)


def find_binary():
    return os.environ.get("GITLEAKS_PATH") or shutil.which("gitleaks")


def run(files):
    """files is a list of (path, text). Returns hits, or None if Gitleaks did not run.

    The files are joined into one stream, so nothing is written to disk.
    """
    binary = find_binary()
    if not binary:
        return None
    starts, parts, line = [], [], 1
    for path, text in files:
        starts.append((line, path))
        parts.append(text + "\n")
        line += text.count("\n") + 1
    try:
        done = subprocess.run(
            [binary, "stdin", "--report-format", "json", "--report-path", "-",
             "--no-banner", "--exit-code", "0", "--ignore-gitleaks-allow"],
            input="".join(parts).encode("utf-8"), capture_output=True, timeout=60, check=True,
        )
        report = json.loads(done.stdout or b"[]")
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        log.warning("Gitleaks did not run: %s", type(error).__name__)
        return None

    hits = []
    for item in report:
        number = item["StartLine"]
        start, path = next((s, p) for s, p in reversed(starts) if s <= number)
        hits.append({"path": path, "line": number - start + 1, "rule": item["RuleID"], "secret": item["Secret"]})
    return hits
