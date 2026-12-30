import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import report, workdir

W, H = 120, 90


with workdir(__file__):
    results = {}
    for width in (3, 11, 120):
        # Use linear black and white: the full-screen mean difference is
        # exactly the changing area fraction.
        dark = bytes(W * H)
        bright = (bytes([1]) * width + bytes(W - width)) * H
        mask = [b - a == 1 for a, b in zip(dark, bright)]
        v = sum(mask) / len(mask)
        # A left-aligned stripe has its maximal overlap at a left-aligned window.
        window = sum(mask[y * W + x] for y in range(H // 3) for x in range(W // 3))
        v_window = window / ((W // 3) * (H // 3))
        results[f"{width}px"] = {"mean_difference": round(v, 4), "full_frame_area": round(v, 4),
                                 "max_one_ninth_window_area": round(v_window, 4)}
    assert results["11px"]["mean_difference"] < .1 and results["11px"]["max_one_ninth_window_area"] > .25
    report(results=results)
