import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ffmpeg, report, workdir

W, H = 64, 48
BG = bytes([90, 90, 90])
FG = bytes([255, 24, 24])


def luma(pixel):
    linear = [v / 255 / 12.92 if v / 255 <= .04045
              else ((v / 255 + .055) / 1.055) ** 2.4 for v in pixel]
    return sum(value * weight for value, weight in zip(linear, [.2126, .7152, .0722]))


def point(pixels, x, y):
    return list(pixels[(y * W + x) * 3:(y * W + x + 1) * 3])


def measure(pixels):
    pairs = [(point(pixels, x, 24), point(pixels, x - 1, 24)) for x in (8, 24)]
    return [{"fg_rgb": fg, "neighbor_rgb": bg,
             "contrast": round((max(a := luma(fg), b := luma(bg)) + .05)
                               / (min(a, b) + .05), 3)}
            for fg, bg in pairs]


with workdir(__file__):
    # Two synthetic stems, respectively one and four pixels wide.
    raw = b"".join(FG if 8 <= y < 40 and (x == 8 or 24 <= x < 28) else BG
                   for y in range(H) for x in range(W))
    ffmpeg("-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-i", "-",
           "-frames:v", "1", "stems.png", data=raw)
    results = {"png": measure(raw)}
    for sampling in ("yuv444p", "yuv420p"):
        for quality in ("lossless", "crf18"):
            output = f"{sampling}_{quality}.mp4"
            quality_options = ("-qp", "0") if quality == "lossless" else ("-crf", "18")
            ffmpeg("-i", "stems.png", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                   "-pix_fmt", sampling, "-c:v", "libx264", "-threads", "1", *quality_options, output)
            converted = ffmpeg("-i", output, "-vf", "scale=in_color_matrix=bt709:in_range=tv",
                               "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo",
                               "-threads", "1", "-")
            results[f"{sampling}_{quality}"] = measure(converted)
    assert results["yuv420p_lossless"][0]["contrast"] < results["yuv444p_lossless"][0]["contrast"]
    report(stem_widths=[1, 4], samples=results)
