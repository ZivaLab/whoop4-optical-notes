"""Rough per-minute check of whether a channel carries a pulse. Needs numpy. This is a screening aid, not a validated detector.

For every full 60 s window of a channel it removes slow drift (a 1 s moving average is subtracted), takes the spectrum,
finds the strongest peak between 0.8 and 3.0 Hz (48 to 180 beats/min) and reports the share of the 0.8 to 5 Hz power that
lies within 0.15 Hz of that peak or of its second harmonic. A share of 0.5 or more is called pulse-like. Slow drift and
breathing sit below 0.5 Hz and are not counted; a peak at the lower edge would otherwise be reported as a pulse. Windows with missing samples, constant
blocks or saturated values are skipped. Both signs of the pulse are accepted.

usage: python channel_report.py <capture.bin>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decode_capture import light_frames, channel_samples, SLOT_NAMES, FS, SAMPLES  # noqa: E402

WIN = int(round(60 * FS))
SATURATED = 524287


def window_stats(x):
    if np.isnan(x).any() or np.ptp(x) == 0 or (x == SATURATED).any():
        return None
    # constant blocks (the sensor holding its last value) are a sign of a channel being switched
    if (np.diff(x) == 0).mean() > 0.2:
        return None
    k = int(round(FS))
    x = x - np.convolve(x, np.ones(k) / k, mode="same")   # remove drift slower than about 1 Hz
    x = x[k:-k]
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
    f = np.fft.rfftfreq(len(x), 1 / FS)
    band = (f >= 0.8) & (f <= 5.0)
    pk_band = (f >= 0.8) & (f <= 3.0)
    if spec[band].sum() == 0:
        return None
    f0 = f[pk_band][np.argmax(spec[pk_band])]
    near = (np.abs(f - f0) <= 0.15) | (np.abs(f - 2 * f0) <= 0.15)
    return 60 * f0, spec[near & band].sum() / spec[band].sum()


def main(path):
    frames = light_frames(path)
    if not frames:
        print("no light frames")
        return 1
    for slot in range(4):
        for lane, tag in enumerate("AB"):
            xs = channel_samples(frames, slot, lane)
            if all(v is None for v in xs):
                continue
            x = np.array([np.nan if v is None else v for v in xs], float)
            n = len(x) // WIN
            rows = [window_stats(x[i * WIN:(i + 1) * WIN]) for i in range(n)]
            ok = [r for r in rows if r]
            pulse = [r for r in ok if r[1] >= 0.5]
            med = f"{np.median([r[0] for r in pulse]):.0f} beats/min" if pulse else "-"
            print(f"{SLOT_NAMES[slot]} lane {tag}: {n} full minutes, {len(ok)} checkable, {len(pulse)} pulse-like; median rate of pulse-like minutes {med}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
