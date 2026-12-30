import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ffmpeg, report, workdir

W, H, RATE, COUNT = 192, 128, 30, 90
CX, CY = 73, 53


def center(pixels):
    selected = [(i % W, i // W, weight) for i, value in enumerate(pixels)
                if (weight := max(value - 32, 0))]
    weights = sum(weight for _, _, weight in selected)
    return (sum(x * weight for x, _, weight in selected) / weights,
            sum(y * weight for _, y, weight in selected) / weights)


with workdir(__file__):
    still = bytes(255 if (x - CX) ** 2 + (y - CY) ** 2 <= 5 ** 2 else 0
                  for y in range(H) for x in range(W))
    results = {}
    for scale in (1, 2, 3):
        f = f"scale={W * scale}:{H * scale}:flags=lanczos," if scale > 1 else ""
        f += (f"zoompan=z='1.4+0.4*(1-cos(PI*on/{COUNT-1}))/2':"
              f"x='{(CX + .5) * scale}-iw/zoom/2':"
              f"y='{(CY + .5) * scale}-ih/zoom/2':d=1:s={W}x{H}:fps={RATE}")
        pixels = ffmpeg("-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}",
                        "-r", str(RATE), "-i", "-", "-vf", f,
                        "-fps_mode", "passthrough", "-pix_fmt", "gray", "-f",
                        "rawvideo", "-threads", "1", "-", data=still * COUNT)
        points = [center(pixels[i:i + W * H]) for i in range(0, len(pixels), W * H)]
        step = max(math.dist(a, b) for a, b in zip(points, points[1:]))
        error = max(math.dist((W / 2 - .5, H / 2 - .5), p) for p in points)
        assert len(points) == COUNT
        results[f"{scale}x"] = {"frames": len(points), "max_step_px": round(step, 3),
                                "max_center_error_px": round(error, 3)}
    assert results["2x"]["max_step_px"] < results["1x"]["max_step_px"]
    assert results["3x"]["max_step_px"] < results["2x"]["max_step_px"]
    report(output_size=[W, H], output_fps=RATE, output=results)
