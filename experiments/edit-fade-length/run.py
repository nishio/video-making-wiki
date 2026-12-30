import array
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ffmpeg, report, workdir

RATE, LENGTH = 48000, 4800


def rms(samples):
    return math.sqrt(sum(sample * sample for sample in samples) / len(samples))


with workdir(__file__):
    wave = array.array("h", [round(8000 * math.cos(2 * math.pi * 500 * i / RATE))
                             for i in range(LENGTH)])
    right = array.array("h", [-sample for sample in wave])
    results = {}
    for fade in (0, 4, 30):
        n = RATE * fade // 1000
        clips = []
        for side, samples in (("out", wave), ("in", right)):
            args = ["-af", f"afade=t={side}:ss={LENGTH - n if side == 'out' else 0}:ns={n}"] if n else []
            clips.append(array.array("h", ffmpeg("-f", "s16le", "-ar", str(RATE), "-ac", "1",
                                                 "-i", "-", *args, "-f", "s16le", "-",
                                                 data=samples.tobytes())))
        before, after = clips
        span = RATE * 30 // 1000
        energy = rms(before[-span:] + after[:span])
        baseline = rms(wave[-span:] + right[:span])
        results[f"{fade}ms"] = {"splice_sample_step": abs(after[0] - before[-1]),
                               "rms_change_over_60ms_db": round(20 * math.log10(energy / baseline), 3)}
    assert results["4ms"]["splice_sample_step"] < results["0ms"]["splice_sample_step"] / 100
    assert results["4ms"]["rms_change_over_60ms_db"] > results["30ms"]["rms_change_over_60ms_db"]
    report(output=results)
