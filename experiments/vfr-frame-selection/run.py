import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ffmpeg, probe, report, save_sample, workdir

TICKS = [0, 7, 13, 24, 29, 42, 52, 64]
W, H = 112, 32
GLYPHS = {
    "0": "111101101101111", "1": "010110010010111", "2": "111001111100111",
    "3": "111001111001111", "4": "101101111001001", "5": "111100111001111",
    "6": "111100111101111", "7": "111001001001001", "8": "111101111101111",
    "9": "111101111001111", ".": "000000000000010", " ": "000000000000000",
}


def frame(index, tick):
    # Render the original ordinal and PTS before encoding/resampling.
    frame = bytearray(W * H)
    label = f"{index:02d} {tick / 20:.2f}"
    for column, char in enumerate(label):
        for bit, value in enumerate(GLYPHS[char]):
            if value == "1":
                for x in range(3):
                    for y in range(3):
                        frame[(8 + bit // 3 * 3 + y) * W
                              + 4 + column * 12 + bit % 3 * 3 + x] = 255
    return bytes(frame)


def extract(*options, before=()):
    pixels = ffmpeg(*before, "-i", "source.mkv", *options, "-fps_mode", "passthrough",
                    "-pix_fmt", "gray", "-f", "rawvideo", "-threads", "1", "-")
    return [images.index(pixels[i:i + W * H]) for i in range(0, len(pixels), W * H)]


with workdir(__file__):
    images = [frame(i, tick) for i, tick in enumerate(TICKS)]
    mapping = str(TICKS[-1])
    for case, tick in reversed(list(enumerate(TICKS[:-1]))):
        mapping = f"if(eq(N,{case}),{tick},{mapping})"
    ffmpeg("-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", "20",
           "-i", "-", "-vf", f"setpts='{mapping}'", "-fps_mode", "passthrough",
           "-c:v", "ffv1", "-threads", "1", "source.mkv", data=b"".join(images))
    save_sample(__file__, "source.mkv")
    pts = [float(item["pts_time"]) for item in
           probe("-show_frames", "-show_entries", "frame=pts_time", "source.mkv")["frames"]]
    assert pts == [tick / 20 for tick in TICKS]
    results = {
        "fps=1": extract("-vf", "fps=1"),
        "fps=1:round=up": extract("-vf", "fps=1:round=up"),
        "at_least_1s_from_last": extract("-vf", "select='isnan(prev_selected_t)+gte(t-prev_selected_t,1)'"),
    }
    for target in (1, 2, 2.1):
        for label, options, before in (
            ("select_gte", ("-vf", f"select='gte(t,{target})'"), ()),
            ("input_ss", (), ("-ss", str(target))),
            ("output_ss", ("-ss", str(target)), ()),
        ):
            results[f"{label}_{target}"] = extract(*options, "-frames:v", "1", before=before)
        expected = [next(i for i, time in enumerate(pts) if time >= target)]
        assert all(results[f"{method}_{target}"] == expected
                   for method in ("select_gte", "input_ss", "output_ss"))
    assert results["at_least_1s_from_last"] == [0, 3, 6]
    report(input_pts=pts, selected={key: [{"frame": i, "source_pts": pts[i]} for i in ids]
                                    for key, ids in results.items()})
