import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ffmpeg, report, run, workdir


with workdir(__file__):
    # Identical 0.4 s quiet gaps. A card changes only during the second gap.
    args = ("-f", "lavfi", "-i",
            "aevalsrc='if(between(t,0.8,1.2)+between(t,2.8,3.2),0,0.25*sin(2*PI*997*t))':s=48000:d=4")
    ffmpeg(*args, "-c:a", "pcm_s16le", "talk.wav")
    ffmpeg("-f", "lavfi", "-i", "color=c=black:s=64x48:r=10:d=4",
           "-vf", "drawbox=x=4:y=4:w=56:h=40:c=white:t=fill:enable='gte(t,3)'",
           "-c:v", "ffv1", "-threads", "1", "cards.mkv")
    results = {}
    for duration in (0.2, 0.5):
        log = run("ffmpeg", "-hide_banner", "-nostdin", "-filter_threads", "1", "-i", "talk.wav",
                  "-af", f"silencedetect=n=-40dB:d={duration}", "-f", "null", "-").stderr.decode()
        starts = re.findall(r"silence_start: ([\d.]+)", log)
        ends = re.findall(r"silence_end: ([\d.]+)", log)
        results[str(duration)] = [[round(float(a), 3), round(float(b), 3)]
                                  for a, b in zip(starts, ends)]
    ffmpeg("-i", "cards.mkv", "-vf",
           "scdet=t=10,metadata=print:key=lavfi.scd.time:file=scenes.txt", "-f", "null", "-")
    cuts = [float(line.split("=")[1]) for line in Path("scenes.txt").read_text().splitlines()
            if line.startswith("lavfi.scd.time=")]
    assert results["0.2"] == [[0.8, 1.2], [2.8, 3.2]]
    assert results["0.5"] == [] and cuts == [3]
    report(silence_seconds=results, visual_changes_seconds=cuts)
