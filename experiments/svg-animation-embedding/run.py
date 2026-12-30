import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import chromium, report, workdir

script = Path(__file__).resolve()
with workdir(script):
    output = chromium(script)
    assert output["img_pause"] == "undefined"
    assert output["inline_pause"] == "function"
    assert output["cx"] == [20, 50]
    assert output["global_id_matches"] == 2 and output["global_selector_matches_first"]
    report(**output)
