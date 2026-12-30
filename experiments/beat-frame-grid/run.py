from fractions import Fraction
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import report, workdir

PERIOD = Fraction(60, 176)
DURATION = Fraction(1, 15)
PULSES = 12


def round_frame(time, fps):
    return int(time * fps + Fraction(1, 2))


def sweep(fps):
    first_on, first_off, rates = set(), set(), set()
    for i in range(100):
        phase = PERIOD * i / 100
        # Round both edges of every synthetic pulse separately.
        on = [round_frame(phase + k * PERIOD, fps) for k in range(PULSES)]
        off = [round_frame(phase + k * PERIOD + DURATION, fps) for k in range(PULSES)]
        first_on.add(on[0])
        first_off.add(off[0])
        edges = sorted(on + off)
        counts = [sum(start <= edge < start + fps for edge in edges)
                  for start in range(off[0] + 1, on[-1] - fps + 1)]
        rates.update(counts)
    return {"first_on_frames": sorted(first_on), "first_off_frames": sorted(first_off),
            "one_second_window_counts": sorted(rates)}


with workdir(__file__):
    results = {str(fps): sweep(fps) for fps in (30, 60)}
    assert len(results["30"]["one_second_window_counts"]) > 1
    report(beats_per_minute=176, pulse_duration_ms=round(float(DURATION)*1000, 3),
           phase_steps=100, rates=results)
