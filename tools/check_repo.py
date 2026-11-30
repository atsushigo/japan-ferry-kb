#!/usr/bin/env python3
"""Offline repo hygiene checks for CI (no network, no Dify).

  - secrets: no tracked .env; no Dify app keys (app-...), Google API keys (AIza...), GitHub tokens, private keys
  - the published app URL must not be changed by a commit unnoticed: it may appear only where listed in ALLOWED_URL_FILES
  - every tracked Python file compiles
Exit code 1 on any problem.
"""
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATTERNS = {
    "Dify app key": re.compile(r"\bapp-[A-Za-z0-9]{20,}\b"),
    "Dify dataset key": re.compile(r"\bdataset-[A-Za-z0-9]{20,}\b"),
    "Google API key": re.compile(r"\bAIza[0-9A-Za-z_\-]{30,}\b"),
    "GitHub token": re.compile(r"\b(ghp|gho|ghs|github_pat)_[A-Za-z0-9_]{20,}\b"),
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
}
PUBLISHED_APP = "zrHrT57PRLr6SimH"  # the public chat URL shared with others; never recreate/replace that app
ALLOWED_URL_FILES = {"tools/check_repo.py"}  # this file holds the id to look for; otherwise it lives only in the GitHub About field


def tracked():
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [f for f in out.splitlines() if f]


def main() -> int:
    bad = []
    files = tracked()
    if any(Path(f).name == ".env" for f in files):
        bad.append(".env is tracked")
    for f in files:
        p = ROOT / f
        if not p.is_file() or p.stat().st_size > 5_000_000:
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for name, rx in PATTERNS.items():
            if rx.search(text):
                bad.append(f"{f}: looks like a {name}")
        if PUBLISHED_APP in text and f not in ALLOWED_URL_FILES:
            bad.append(f"{f}: contains the published app id (keep it out of files, or add the file to ALLOWED_URL_FILES on purpose)")
        if f.endswith(".py"):
            try:
                compile(text, f, "exec")
            except SyntaxError as e:
                bad.append(f"{f}: syntax error {e}")
    for b in bad:
        print("FAIL", b)
    print("OK" if not bad else f"{len(bad)} problem(s)", f"({len(files)} tracked files)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
