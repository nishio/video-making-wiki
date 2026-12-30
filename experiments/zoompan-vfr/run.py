import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ffmpeg, probe, report, workdir

W, H, FPS = 64, 32, 25
TICKS = [0, 1, 5, 6, 10, 15]


def inspect(filename):
    samples = ffmpeg("-i", filename, "-fps_mode", "passthrough", "-pix_fmt", "gray",
                     "-f", "rawvideo", "-threads", "1", "-")
    ids = list(samples[::W * H])
    pts = [int(round(float(f["pts_time"]) * 1000)) for f in
           probe("-select_streams", "v", "-show_frames", "-show_entries",
                 "frame=pts_time", filename)["frames"]]
    return {"ids": ids, "pts_ms": pts}


with workdir(__file__):
    mapping = str(TICKS[-1])
    for i, tick in reversed(list(enumerate(TICKS[:-1]))):
        mapping = f"if(eq(N,{i}),{tick},{mapping})"
    pixels = b"".join(bytes([24 + i * 32]) * W * H for i in range(len(TICKS)))
    ffmpeg("-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-vf", f"setpts='{mapping}'", "-fps_mode", "passthrough",
           "-c:v", "ffv1", "-threads", "1", "input.mkv", data=pixels)
    zoom = f"zoompan=z=1.4:d=1:s={W}x{H}:fps={FPS}"
    for name, filters in (("direct", zoom), ("cfr_first", f"fps={FPS},{zoom}")):
        ffmpeg("-i", "input.mkv", "-vf", filters, "-fps_mode", "passthrough",
               "-c:v", "ffv1", "-threads", "1", f"{name}.mkv")
    results = {name: inspect(f"{name}.mkv") for name in ("input", "direct", "cfr_first")}
    assert results["direct"]["ids"] == results["input"]["ids"]
    assert results["direct"]["pts_ms"][-1] < results["input"]["pts_ms"][-1]
    assert results["cfr_first"]["pts_ms"][-1] == results["input"]["pts_ms"][-1]
    report(results=results)
