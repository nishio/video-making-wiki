import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import chromium, report, workdir

script = Path(__file__).resolve()
with workdir(script):
    output = chromium(script)
    trials = output["results"]
    assert len({row["canvas"] for row in trials.values()}) == 1
    assert len({row["screenshot"] for row in trials.values()}) == 3
    report(**output)
