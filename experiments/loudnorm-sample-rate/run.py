import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ffmpeg, probe, report, save_sample, run, workdir


def normalize(filters, *output):
    log = run("ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-loglevel", "info",
              "-y", "-filter_threads", "1", "-threads", "1", "-i", "tone.wav",
              "-af", filters, *output).stderr.decode()
    match = re.search(r'\{\s*"input_i".*?\}', log, flags=re.S)
    return json.loads(match[0])


def measure(base):
    return normalize(base + ":print_format=json", "-f", "null", "-")


def second_pass(base):
    stats = measure(base)
    fields = {"I": "input_i", "TP": "input_tp", "LRA": "input_lra", "thresh": "input_thresh"}
    measured = "".join(f":measured_{name}={stats[key]}" for name, key in fields.items())
    return base + measured + f":offset={stats['target_offset']}:linear=true"


def sample_rate(filename):
    info = probe("-select_streams", "a:0", "-show_entries", "stream=sample_rate", filename)
    return int(info["streams"][0]["sample_rate"])


with workdir(__file__):
    ffmpeg("-f", "lavfi", "-i", "sine=f=997:r=48000:d=12", "-af",
           "volume='if(lt(t,4),0.4,if(lt(t,8),0.7,1))':eval=frame", "-c:a", "pcm_s16le", "tone.wav")
    ffmpeg("-i", "tone.wav", "-c:a", "flac", "-threads", "1", "tone.flac")
    save_sample(__file__, "tone.flac")
    dynamic = "loudnorm=I=-16:TP=-1.5:LRA=11"
    modes = {"one_pass": dynamic, "two_pass": second_pass(dynamic),
             "two_pass_peak_fallback": second_pass("loudnorm=I=-8:TP=-8:LRA=11")}
    codecs = {"pcm": ("pcm_s16le", "wav"), "aac": ("aac", "m4a")}
    results = {}
    for mode, filters in modes.items():
        results[mode] = {}
        for label, (codec, extension) in codecs.items():
            for explicit in (False, True):
                args = ["-ar", "48000"] if explicit else []
                key = f"{label}_{'48000' if explicit else 'auto'}"
                filename = f"{mode}_{key}.{extension}"
                stats = normalize(filters + ":print_format=json", *args, "-c:a", codec,
                                  "-threads", "1", filename)
                results[mode][key] = [stats["normalization_type"], sample_rate(filename)]
    report(input_rate=sample_rate("tone.wav"), outputs=results)
    assert results["one_pass"]["pcm_auto"] == ["dynamic", 192000]
    assert results["two_pass"]["pcm_auto"] == ["linear", 48000]
    assert results["two_pass_peak_fallback"]["pcm_auto"] == ["dynamic", 192000]
    assert all(codec["pcm_48000"][1] == codec["aac_48000"][1] == 48000
               for codec in results.values())
