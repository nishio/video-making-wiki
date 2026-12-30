import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import chromium, report, workdir

script = Path(__file__).resolve()
with workdir(script):
    result = chromium(script)
    assert all(one == two == 5 + time * 30 for time, _, one, two in result["cases"])
    report(**result)
