import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import chromium, report, workdir

script = Path(__file__).resolve()
with workdir(script):
    result = chromium(script)
    cases = result["cases"]
    report(**result)
    assert all(cases[font][language]["platform_fonts"] for font in cases
               for language in ("ja", "zh-CN"))
    hiragino = cases['"Hiragino Sans", sans-serif']
    pingfang = cases['"PingFang SC", sans-serif']
    assert hiragino["ja"] == hiragino["zh-CN"]
    assert pingfang["ja"] == pingfang["zh-CN"]
    assert hiragino["ja"]["screenshot"] != pingfang["ja"]["screenshot"]
