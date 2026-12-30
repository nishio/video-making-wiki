import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ffmpeg, probe, report, workdir

W, H, FPS = 64, 32, 30
REMOVED = list(range(5, 8)) + list(range(16, 21))


def extract(filename):
    pixels = ffmpeg("-i", filename, "-fps_mode", "passthrough", "-pix_fmt", "gray",
                    "-f", "rawvideo", "-threads", "1", "-")
    ids = [pixels[offset] for offset in range(0, len(pixels), W * H)]
    info = probe("-show_frames", "-show_entries", "frame=pts_time", filename)
    pts = [float(item["pts_time"]) for item in info["frames"]]
    return {"frames": len(ids), "unique_frames": len(set(ids)),
            "longest_pts_gap_ms": round(max(b - a for a, b in zip(pts, pts[1:])) * 1000),
            "missing_numbers": sorted(set(range(FPS)) - set(ids)),
            "duplicated_frames": len(ids) - len(set(ids))}


with workdir(__file__):
    raw = b"".join(bytes([i]) * W * H for i in range(FPS))
    ffmpeg("-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "ffv1", "-threads", "1", "reference.mkv",
           data=raw)
    select = "select='not(between(n,5,7)+between(n,16,20))'"
    ffmpeg("-i", "reference.mkv", "-vf", select, "-fps_mode", "passthrough",
           "-c:v", "ffv1", "-threads", "1", "capture.mkv")
    ffmpeg("-i", "capture.mkv", "-vf", "fps=30", "-fps_mode", "passthrough",
           "-c:v", "ffv1", "-threads", "1", "cfr.mkv")
    reference = extract("reference.mkv")
    capture = extract("capture.mkv")
    cfr = extract("cfr.mkv")
    assert capture["missing_numbers"] == cfr["missing_numbers"] == REMOVED
    assert reference["duplicated_frames"] == capture["duplicated_frames"] == 0
    assert reference["frames"] == cfr["frames"] == FPS
    assert cfr["duplicated_frames"] == len(REMOVED)
    report(per_frame_render=reference, capture_with_gaps=capture, converted_to_cfr=cfr)
