import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ffmpeg, probe, report, save_sample, workdir

COLORS = [(0, 0, 0), (255, 255, 255), (128, 128, 128),
          (255, 0, 0), (0, 255, 0), (0, 0, 255)]
W, H = 48 * len(COLORS), 48
BT709 = ["-colorspace", "bt709", "-color_primaries", "bt709",
         "-color_trc", "bt709"]


def inspect(name):
    stream = probe("-select_streams", "v:0", "-show_entries",
                   "stream=color_space,color_range,color_transfer,color_primaries",
                   name)["streams"][0]
    pixel_format = "yuvj420p" if stream.get("color_range") == "pc" else "yuv420p"
    data = ffmpeg("-i", name, "-frames:v", "1", "-pix_fmt", pixel_format,
                  "-f", "rawvideo", "-threads", "1", "-")
    pixels = []
    for index in range(len(COLORS)):
        x, y = index * 48 + 24, 24
        uv = (y // 2) * (W // 2) + x // 2
        pixels.append([data[y * W + x], data[W * H + uv],
                       data[W * H * 5 // 4 + uv]])
    return {"tags": stream, "YUV": pixels}


with workdir(__file__):
    rgb = b"".join(bytes(color) * 48 for color in COLORS) * H
    ffmpeg("-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{W}x{H}",
           "-i", "-", "-frames:v", "1", "chart.png", data=rgb)
    save_sample(__file__, "chart.png")
    tests = {
        "default": ([], [], "yuv420p"),
        "output_options": ([], BT709 + ["-color_range", "tv"], "yuv420p"),
        "601_tv": (["-vf", "scale=out_color_matrix=bt601:out_range=tv"], [], "yuv420p"),
        "709_tv": (["-vf", "scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709"],
                   BT709 + ["-color_range", "tv"], "yuv420p"),
        "709_pc": (["-vf", "scale=out_color_matrix=bt709:out_range=pc"],
                   BT709 + ["-color_range", "pc"], "yuvj420p"),
    }
    results = {}
    for label, (filters, tags, pixel_format) in tests.items():
        video = label + ".mp4"
        ffmpeg("-i", "chart.png", *filters, "-c:v", "libx264", "-qp", "0",
               "-threads", "1", "-pix_fmt", pixel_format, *tags, video)
        results[label] = inspect(video)
    ffmpeg("-i", "default.mp4", "-c:v", "copy", "-bsf:v",
           "h264_metadata=video_full_range_flag=0:colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
           "metadata_only.mp4")
    results["metadata_only"] = inspect("metadata_only.mp4")
    assert results["default"]["YUV"] == results["601_tv"]["YUV"]
    assert results["output_options"]["YUV"] == results["709_tv"]["YUV"]
    assert results["metadata_only"]["YUV"] == results["default"]["YUV"]
    assert results["709_tv"]["tags"] == results["metadata_only"]["tags"]
    assert results["709_tv"]["YUV"][3][0] != results["default"]["YUV"][3][0]
    assert [row[0] for row in results["709_tv"]["YUV"][:2]] == [16, 235]
    assert [row[0] for row in results["709_pc"]["YUV"][:2]] == [0, 255]
    # Interpret the same nonlinear RGB samples as SDR BT.2020.
    ffmpeg("-i", "chart.png", "-vf", "scale=out_color_matrix=bt2020:out_range=tv",
           "-pix_fmt", "yuv420p", "-c:v", "libx264", "-qp", "0", "-threads", "1", "2020.mp4")
    ffmpeg("-i", "2020.mp4", "-c:v", "copy", "-bsf:v",
           "h264_metadata=video_full_range_flag=0:colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
           "2020_relabel.mp4")
    for fast in (0, 1):
        ffmpeg("-i", "2020.mp4", "-vf",
               f"colorspace=iall=bt2020:irange=tv:all=bt709:range=tv:format=yuv420p:fast={fast}",
               "-c:v", "libx264", "-qp", "0", "-threads", "1", f"2020_convert_{fast}.mp4")
    gamut = {key: inspect(key + ".mp4") for key in
             ("2020", "2020_relabel", "2020_convert_0", "2020_convert_1")}
    assert gamut["2020"]["YUV"] == gamut["2020_relabel"]["YUV"]
    assert gamut["2020_convert_0"]["YUV"] != gamut["2020_relabel"]["YUV"]
    assert gamut["2020_convert_0"]["YUV"] != gamut["2020_convert_1"]["YUV"]
    report(RGB=COLORS, exports=results, bt2020_to_709=gamut)
