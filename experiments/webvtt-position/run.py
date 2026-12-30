import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import chromium, ffmpeg, report, workdir

W, H = 320, 240
script = Path(__file__).resolve()


def white_bounds(image):
    rgb = ffmpeg("-i", image, "-frames:v", "1", "-pix_fmt", "rgb24",
                 "-f", "rawvideo", "-threads", "1", "-")
    assert len(rgb) == W * H * 3
    white = [i // (W * 3) for i in range(0, len(rgb), 3)
             if min(rgb[i:i + 3]) > 220]
    return [min(white), max(white)]


with workdir(script):
    output = chromium(script)
    assert output["height"] == H
    assert all(cue["active"] == 1 for cue in output["cues"].values())
    rows = {key: white_bounds(key + ".png") for key in output["cues"]}
    assert rows["top"][1] < 176 <= rows["default"][0]
    report(**output, caption_rows=rows, title_band_start=176)
