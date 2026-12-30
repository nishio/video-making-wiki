import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import chromium, report, workdir

script = Path(__file__).resolve()
with workdir(script):
    result = chromium(script)
    assert result["first_four_are_epoch_seconds"]
    assert not result["original_first_is_zero"] and result["subtract_first_yields_zero"]
    report(**result)
