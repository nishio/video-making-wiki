import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ffmpeg, report, workdir

W, H, FPS = 128, 96, 30


def filter_pixels(raw, options):
    return ffmpeg("-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                  "-i", "-", "-vf", f"photosensitivity=frames=30:{options}",
                  "-pix_fmt", "rgb24", "-f", "rawvideo", "-threads", "1", "-", data=raw)


with workdir(__file__):
    results = {}
    stride = W * H * 3
    for label, stripe in (("full_frame", W), ("left_eighth", W // 8)):
        dark = bytes(stride)
        bright = (bytes([255]) * stripe * 3 + bytes((W - stripe) * 3)) * H
        data = b"".join(bright if (i // 3) % 2 else dark for i in range(60))
        results[label] = {}
        for threshold in (0.5, 1, 2):
            for bypass in (0, 1):
                out = filter_pixels(data, f"threshold={threshold}:bypass={bypass}")
                assert len(out) == len(data)
                changed = sum(data[i:i + stride] != out[i:i + stride]
                              for i in range(0, len(out), stride))
                results[label][f"threshold_{threshold}_bypass_{bypass}"] = changed
                if bypass:
                    assert changed == 0
    rejected = subprocess.run(("ffmpeg", "-hide_banner", "-nostdin", "-filter_threads", "1",
                               "-f", "lavfi", "-i", "color=size=128x96:duration=1",
                               "-vf", "photosensitivity=blend=0", "-f", "null", "-"),
                              capture_output=True)
    assert rejected.returncode != 0 and b"Option not found" in rejected.stderr
    assert any(value > 0 for row in results.values() for value in row.values())
    report(output_frames_changed=results, blend_option_exit=rejected.returncode)
