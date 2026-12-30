import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import report, run, workdir


with workdir(__file__):
    common = ("ffmpeg", "-hide_banner", "-nostdin", "-nostats", "-loglevel", "info",
              "-filter_threads", "1", "-f", "lavfi", "-i", "sine=f=997:r=48000:d=3", "-af")
    output = ("-f", "null", "-")
    with_file = subprocess.run((*common, "loudnorm=print_format=json:stats_file=stats.json", *output),
                               capture_output=True, text=True)
    with_stderr = run(*common, "loudnorm=print_format=json", *output).stderr.decode()
    stats = json.loads(re.search(r'\{\s*"input_i".*?\}', with_stderr, re.S)[0])
    assert with_file.returncode != 0 and "Option not found" in with_file.stderr
    assert not Path("stats.json").exists()
    assert all(key in stats for key in ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset"))
    report(stats_file_exit=with_file.returncode, stats_file_created=False, stderr_statistics=stats)
