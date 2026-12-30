import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ffmpeg, probe, report, workdir

W, H = 64, 48


def video_pixel(raw, frame, x, y, channels):
    i = ((frame * H + y) * W + x) * channels
    return list(raw[i:i + channels])


with workdir(__file__):
    Path("caption.srt").write_text("1\n00:00:00,250 --> 00:00:00,750\n短い字幕です。\n",
                                   encoding="utf-8")
    cue = probe("-show_packets", "-show_entries", "packet=pts_time,duration_time",
                "caption.srt")["packets"][0]
    text = ffmpeg("-i", "caption.srt", "-map", "0:s:0", "-c:s", "srt",
                  "-f", "srt", "-").decode("utf-8").splitlines()[-2]
    assert text == "短い字幕です。"
    overlay = b"".join(bytes([255, 0, 0, 255]) if frame in (1, 2) and 16 <= x < 48
                       and 12 <= y < 36 else bytes(4)
                       for frame in range(4) for y in range(H) for x in range(W))
    ffmpeg("-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "4", "-i", "-",
           "-c:v", "qtrle", "-pix_fmt", "argb", "-threads", "1", "title.mov", data=overlay)
    rgba = ffmpeg("-i", "title.mov", "-pix_fmt", "rgba", "-f", "rawvideo", "-threads", "1", "-")
    assert rgba == overlay
    result = ffmpeg("-f", "lavfi", "-i", f"color=c=blue:s={W}x{H}:r=4:d=1",
                    "-i", "title.mov", "-filter_complex", "overlay=format=rgb",
                    "-pix_fmt", "rgb24", "-f", "rawvideo", "-threads", "1", "-")
    center = [video_pixel(result, frame, W // 2, H // 2, 3) for frame in range(4)]
    outside = [video_pixel(result, frame, 0, 0, 3) for frame in range(4)]
    assert center[1:3] == [[255, 0, 0]] * 2 and center[0] == center[3] == outside[0]
    assert len(set(map(tuple, outside))) == 1
    assert [float(cue[key]) for key in ("pts_time", "duration_time")] == [.25, .5]
    report(srt={**cue, "text": text}, alpha_pixels_exact=True, overlay_center=center, overlay_outside=outside)
