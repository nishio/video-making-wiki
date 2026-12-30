import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ffmpeg, report, workdir

EDGE_FRAMES = (5, 10, 15, 20)
W, H, FPS = 64, 48, 30


def encoded(linear):
    return round(255 * (12.92 * linear if linear <= .0031308
                        else 1.055 * linear ** (1 / 2.4) - .055))


def luminance(byte):
    c = byte / 255
    return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4


def count(levels):
    data = b"".join(bytes([encoded(levels[sum(i >= j for j in EDGE_FRAMES)])]) * W * H
                    for i in range(FPS))
    ffmpeg("-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "ffv1", "-threads", "1", "cards.mkv", data=data)
    decoded = ffmpeg("-i", "cards.mkv", "-pix_fmt", "gray", "-f", "rawvideo",
                     "-threads", "1", "-")
    assert data == decoded
    values = [luminance(x) for x in decoded[::W * H]]
    changes = [(i, 1 if b > a else -1) for i, (a, b) in enumerate(zip(values, values[1:]), 1)
               if abs(b - a) > .20]
    directions = [direction for _, direction in changes]
    # Count up/down pairs without reusing an edge.
    pending = None
    excursions = 0
    for direction in directions:
        if pending is not None and direction != pending:
            excursions += 1
            pending = None
        else:
            pending = direction
    return {"single_changes": len(changes), "reversal_pairs": excursions,
            "positions": [i for i, _ in changes]}


with workdir(__file__):
    results = {"monotone": count([0, .23, .46, .69, .92]),
               "alternating": count([0, .23, 0, .23, 0])}
    assert results["monotone"]["single_changes"] == results["alternating"]["single_changes"] == 4
    assert results["monotone"]["reversal_pairs"] == 0 and results["alternating"]["reversal_pairs"] == 2
    report(one_second=results)
