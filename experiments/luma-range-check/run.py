import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ffmpeg, report, workdir


with workdir(__file__):
    w, h = 32, 32
    chart = [
        ("nominal", 128, 0), ("headroom_low", 8, 64), ("headroom_high", 240, 64),
        ("preferred_low", 4, 32), ("preferred_high", 247, 32)
    ]
    uv = bytes([128]) * (w * h // 2)
    frames = [bytes([value]) * count + bytes([128]) * (w * h - count) + uv
              for _, value, count in chart]
    ffmpeg("-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{w}x{h}",
           "-i", "-", "-vf", "signalstats=stat=brng,metadata=print:file=stats.txt",
           "-f", "null", "-", data=b"".join(frames))
    stats = []
    for line in Path("stats.txt").read_text().splitlines():
        if line.startswith("frame:"):
            stats.append({})
        elif "lavfi.signalstats." in line:
            key, value = line.removeprefix("lavfi.signalstats.").split("=")
            stats[-1][key] = float(value)
    results = {name: {"BRNG": stats[i]["BRNG"], "YMIN": stats[i]["YMIN"],
                      "YMAX": stats[i]["YMAX"],
                      "luma_outside_5_to_246": round(count / (w * h), 5)
                      if value < 5 or value > 246 else 0}
               for i, (name, value, count) in enumerate(chart)}
    assert results["headroom_low"]["BRNG"] > 0 and results["headroom_low"]["luma_outside_5_to_246"] == 0
    assert results["headroom_high"]["BRNG"] > 0 and results["headroom_high"]["luma_outside_5_to_246"] == 0
    assert results["preferred_low"]["YMIN"] < 5 and results["preferred_high"]["YMAX"] > 246
    report(results=results)
