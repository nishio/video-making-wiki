import array
import math
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ffmpeg, probe, report, workdir

FPS, RATE, W, H = 30, 48000, 32, 24
FRAMES = 12
SAMPLES_PER_FRAME = RATE // FPS
VIDEO_CODEC = ("-c:v", "libx264", "-preset", "ultrafast", "-crf", "18", "-threads", "1")
AUDIO_CODEC = ("-c:a", "aac", "-b:a", "128k")


def offsets(filename, count):
    frames = probe("-select_streams", "v:0", "-show_frames", "-show_entries",
                   "frame=pts_time", filename)["frames"]
    video = ffmpeg("-i", filename, "-fps_mode", "passthrough", "-pix_fmt", "gray",
                   "-f", "rawvideo", "-threads", "1", "-")
    video_marks = [float(frame["pts_time"]) for i, frame in enumerate(frames)
                   if video[i * W * H] > 128]
    decoded_frames = probe("-select_streams", "a", "-show_frames", "-show_entries",
                           "frame=pts_time,nb_samples", filename)["frames"]
    raw = ffmpeg("-i", filename, "-map", "0:a:0", "-c:a", "pcm_s16le", "-f", "s16le", "-")
    audio = array.array("h", raw)
    audio_marks = []
    offset = 0
    for frame in decoded_frames:
        count_samples = frame["nb_samples"]
        for i, sample in enumerate(audio[offset:offset + count_samples]):
            time = float(frame["pts_time"]) + i / RATE
            if abs(sample) > 6000 and (not audio_marks or time - audio_marks[-1] > 0.2):
                audio_marks.append(time)
        offset += count_samples
    assert offset == len(audio)
    assert len(video_marks) == len(audio_marks) == count
    ms = [round((a - v) * 1000, 3) for v, a in zip(video_marks, audio_marks)]
    return {"offset_ms": ms, "maximum_absolute_offset_ms": max(map(abs, ms))}


with workdir(__file__):
    image = b"".join(bytes([235 if i == 2 else 16]) * W * H for i in range(FRAMES))
    ffmpeg("-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "ffv1", "-threads", "1", "video.nut", data=image)
    tick = array.array("h", [0] * (FRAMES * SAMPLES_PER_FRAME))
    for i in range(2 * SAMPLES_PER_FRAME, 3 * SAMPLES_PER_FRAME):
        tick[i] = round(12000 * math.sin(2 * math.pi * 1000 * i / RATE))
    with wave.open("audio.wav", "wb") as wav:
        wav.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        wav.writeframes(tick.tobytes())
    ffmpeg("-i", "video.nut", "-i", "audio.wav", "-pix_fmt", "yuv420p",
           *VIDEO_CODEC, *AUDIO_CODEC, "segment.mp4")
    results = {}
    for count in (2, 10):
        Path("inputs.txt").write_text("file 'segment.mp4'\n" * count)
        ffmpeg("-f", "concat", "-i", "inputs.txt", "-c", "copy", "copy.mp4")
        split_v = "".join(f"[v{i}]" for i in range(count))
        split_a = "".join(f"[a{i}]" for i in range(count))
        concat = "".join(f"[v{i}][a{i}]" for i in range(count))
        graph = (f"[0:v]split={count}{split_v};[1:a]asplit={count}{split_a};"
                 f"{concat}concat=n={count}:v=1:a=1[v][a]")
        ffmpeg("-i", "video.nut", "-i", "audio.wav", "-filter_complex", graph,
               "-map", "[v]", "-map", "[a]", "-pix_fmt", "yuv420p",
               *VIDEO_CODEC, *AUDIO_CODEC, "graph.mp4")
        results[str(count)] = {"stream_copy": offsets("copy.mp4", count),
                               "filter_graph": offsets("graph.mp4", count)}
    report(sample_rate=RATE, fps=FPS, segment_frames=FRAMES, results=results)
    assert results["10"]["filter_graph"]["maximum_absolute_offset_ms"] < 2
    assert results["10"]["stream_copy"]["maximum_absolute_offset_ms"] < 2
