import html
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import report, run, workdir

CHROME = Path(os.environ.get("CHROMIUM", Path.home() / "Library/Caches/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-mac-arm64/chrome-headless-shell"))
VERSION = "156.0.8078.4"
INPUT = Path(__file__).with_name("input.html").resolve()


with workdir(__file__):
    version = run(CHROME, "--version").stdout.decode().split()[-1]
    assert version == VERSION
    # Use a fresh profile each time. The fixture has no external resources.
    result = run(CHROME, "--single-process", "--disable-gpu", "--disable-background-networking",
                 "--disable-component-update", "--disable-sync", "--no-first-run",
                 "--no-default-browser-check", "--disable-breakpad",
                 "--host-resolver-rules=MAP * ~NOTFOUND", "--disable-quic",
                 f"--user-data-dir={Path.cwd() / 'profile'}", "--dump-dom", INPUT.as_uri())
    payload = re.search(r'<pre id="result">(.*?)</pre>', result.stdout.decode(), re.S)
    results = json.loads(html.unescape(payload[1]))
    assert results["supported"]
    different = [row for row in results["samples"] if row["normal"] != row["auto-phrase"]]
    report(chrome=version, different_cases=len(different), **results)
