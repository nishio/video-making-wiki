import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ffmpeg, report, workdir

W, H = 768, 432


def linear(value):
    c = value / 255
    return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4


with workdir(__file__):
    results = {}
    for stroke in (1, 2, 4, 8):
        for phase in (0, 1, 2, 3):
            left = 160 + phase
            bright = bytes(255 if left <= x < left + stroke and 56 <= y < 376 else 0
                           for y in range(H) for x in range(W))
            pair = bytes(W * H) + bright
            row = {"original_pixels_over_0.1": sum(v > 0 for v in bright)}
            for w, h in ((192, 108), (384, 216)):
                out = ffmpeg("-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-i", "-",
                             "-vf", f"scale={w}:{h}:flags=area", "-pix_fmt", "gray",
                             "-f", "rawvideo", "-threads", "1", "-", data=pair)
                threshold = sum(linear(b) - linear(a) >= .1
                                for a, b in zip(out[:w*h], out[w*h:]))
                row[f"{w}x{h}_estimated_source_px"] = threshold * W * H // (w * h)
            results[f"{stroke}px_offset_{phase}"] = row
    assert any(row["192x108_estimated_source_px"] == 0 for row in results.values())
    assert all(results[f"1px_offset_{phase}"]["384x216_estimated_source_px"] > 0
               for phase in range(4))
    report(results=results)
