import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import chromium, report, workdir

script = Path(__file__).resolve()
with workdir(script):
    output = chromium(script)
    assert output["reduce"] == {"reduce": True, "visible": False}
    assert output["no-preference"] == {"reduce": False, "visible": True}
    report(**output)
