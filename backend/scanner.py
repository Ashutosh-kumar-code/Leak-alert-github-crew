"""Download a public GitHub repository and look for exposed secrets.

Nothing from the repository is written to disk or executed, and a full
secret is never returned.
"""
import hashlib
import io
import math
import re
import urllib.error
import urllib.request
import zipfile
from collections import Counter

import gitleaks
from explain import add_explanations

MAX_ZIP_BYTES = 20 * 1024 * 1024
MAX_FILE_BYTES = 1024 * 1024
MAX_TOTAL_BYTES = 50 * 1024 * 1024
MAX_FILES = 2000
MAX_FINDINGS = 100

REPO_URL = re.compile(r"https://github\.com/([A-Za-z0-9-]{1,39})/([A-Za-z0-9_.-]{1,100}?)(?:\.git)?/?")
SKIP_PATH = re.compile(r"(^|/)(node_modules|vendor|dist|build|\.git)/|(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|\.min\.js)$")

REVOKE = "Revoke this key in the provider's dashboard, create a new one and load it from an environment variable."

# name, pattern, risk, fix. Group 1 (when present) is the secret itself.
RULES = [
    ("Private key", r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY(?: BLOCK)?-----", "High",
     "Replace the key pair and keep the new private key outside the repository."),
    ("AWS access key", r"\b((?:AKIA|ASIA)[0-9A-Z]{16})\b", "High", REVOKE),
    ("GitHub token", r"\b(gh[pousr]_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{50,255})\b", "High", REVOKE),
    ("Stripe live key", r"\b((?:sk|rk)_live_[A-Za-z0-9]{20,})\b", "High", REVOKE),
    ("Stripe test key", r"\b((?:sk|rk)_test_[A-Za-z0-9]{20,})\b", "Low", REVOKE),
    ("AI service key", r"\b(sk-(?:proj-|ant-)?[A-Za-z0-9_-]{20,})", "High", REVOKE),
    ("Google API key", r"\b(AIza[0-9A-Za-z_-]{35})", "High", REVOKE),
    ("Slack token", r"\b(xox[baprs]-[A-Za-z0-9-]{10,})", "High", REVOKE),
    ("Database password", r"\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis|amqp)://[^\s:/@'\"]*:([^\s@'\"]{4,})@", "High",
     "Change the database password, then move the connection string into an environment variable."),
]
RULES = [(name, re.compile(pattern), risk, fix) for name, pattern, risk, fix in RULES]

# Anything assigned to a name like password/secret/token in quotes.
GENERIC = re.compile(
    r"(?i)(?:password|passwd|secret|token|api[_-]?key|access[_-]?key)[\w-]*[\"']?\s*[:=]\s*[\"']([^\"'\s]{8,100})[\"']"
)
PLACEHOLDER = re.compile(r"(?i)(example|sample|dummy|changeme|change_me|your[_-]|xxxx|\*\*\*\*|<.*>|\$\{|\{\{|process\.env|os\.environ|^password)")


class ScanError(Exception):
    pass


def parse_repo_url(url):
    match = REPO_URL.fullmatch(url.strip())
    if not match or match.group(2) in (".", ".."):
        raise ScanError("Enter a public GitHub address like https://github.com/owner/repository")
    return match.group(1), match.group(2)


def download_zip(owner, repo):
    url = f"https://codeload.github.com/{owner}/{repo}/zip/HEAD"
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            data = response.read(MAX_ZIP_BYTES + 1)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            raise ScanError("Repository not found. It must exist and be public.") from error
        raise ScanError(f"GitHub returned error {error.code}.") from error
    except (urllib.error.URLError, TimeoutError) as error:
        raise ScanError("Could not reach GitHub. Try again.") from error
    if len(data) > MAX_ZIP_BYTES:
        raise ScanError("This repository is too large for this version (limit 20 MB).")
    return data


def mask(secret):
    if len(secret) < 12:
        return f"{secret[:2]}****"
    return f"{secret[:4]}****{secret[-2:]}"


def entropy(text):
    return -sum(n / len(text) * math.log2(n / len(text)) for n in Counter(text).values())


def finding(path, line, name, secret, risk, fix):
    # The id is built from the location only, so it reveals nothing about the secret.
    key = hashlib.sha256(f"{path}:{line}:{name}".encode()).hexdigest()[:12]
    shown = "hidden" if name == "Private key" else mask(secret)
    return {"id": key, "file": path, "line": line, "type": name, "secret": shown, "risk": risk, "fix": fix}


def scan_text(path, text):
    results = []
    for number, line in enumerate(text.split("\n"), 1):
        if len(line) > 2000:
            continue
        matched = False
        for name, pattern, risk, fix in RULES:
            for match in pattern.finditer(line):
                secret = match.group(match.lastindex or 0)
                if PLACEHOLDER.search(secret):
                    continue
                results.append(finding(path, number, name, secret, risk, fix))
                matched = True
        if matched:
            continue
        for match in GENERIC.finditer(line):
            secret = match.group(1)
            if not PLACEHOLDER.search(secret) and entropy(secret) >= 3.0:
                results.append(finding(path, number, "Possible secret", secret, "Low",
                                       "If this is real, change it and load it from an environment variable."))
    return results


def gitleaks_findings(hits, ours):
    """Turn Gitleaks hits into findings, skipping lines our own rules already reported."""
    seen = {(f["file"], f["line"]) for f in ours}
    results = []
    for hit in hits:
        place = (hit["path"], hit["line"])
        if place in seen or PLACEHOLDER.search(hit["secret"]):
            continue
        seen.add(place)
        rule = hit["rule"]
        name = "Private key" if rule == "private-key" else rule.replace("-", " ").capitalize()
        risk = "Low" if rule == "generic-api-key" else "High"
        results.append(finding(*place, name, hit["secret"], risk, REVOKE))
    return results


def grade(findings):
    high = sum(f["risk"] == "High" for f in findings)
    if not findings:
        return "A"
    if high == 0:
        return "B"
    if high == 1:
        return "C"
    return "D" if high < 5 else "F"


def scan_zip(data):
    findings, texts, scanned, skipped, total = [], [], 0, 0, 0
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
        entries = [e for e in archive.infolist() if not e.is_dir()]
        for index, entry in enumerate(entries):
            # GitHub puts everything inside a "repo-ref/" folder.
            path = entry.filename.split("/", 1)[-1]
            if SKIP_PATH.search(path):
                continue
            if index >= MAX_FILES or total >= MAX_TOTAL_BYTES or len(findings) >= MAX_FINDINGS:
                skipped += 1
                continue
            with archive.open(entry) as handle:
                raw = handle.read(MAX_FILE_BYTES + 1)
            total += len(raw)
            if len(raw) > MAX_FILE_BYTES or b"\0" in raw[:8000]:
                skipped += 1
                continue
            scanned += 1
            text = raw.decode("utf-8", errors="replace")
            texts.append((path, text))
            findings += scan_text(path, text)
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError) as error:
        raise ScanError("The downloaded archive could not be read.") from error
    hits = gitleaks.run(texts)
    if hits is not None:
        findings += gitleaks_findings(hits, findings)
    findings = sorted(findings, key=lambda f: f["risk"] != "High")[:MAX_FINDINGS]
    return {"findings": findings, "grade": grade(findings), "filesScanned": scanned, "filesSkipped": skipped,
            "gitleaks": hits is not None}


def scan_repo(url):
    owner, repo = parse_repo_url(url)
    report = scan_zip(download_zip(owner, repo))
    add_explanations(report["findings"])
    return {"repo": f"{owner}/{repo}", **report}
