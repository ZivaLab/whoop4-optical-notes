"""Write a synthetic capture file in the format read by decode_capture.py, for tests and for trying the tools.

The signal is invented (a pulse of 72 beats/min plus noise on a constant level); it contains no recording of any person.
usage: python make_synthetic_capture.py <out.bin> [--seconds 180] [--lit green,red,ir] [--drop-every 37]
"""
import argparse
import math
import os
import random
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import whoopframe as wf  # noqa: E402
from decode_capture import SLOT_OFFSET, FS  # noqa: E402


def light_frame(counter, unix, levels, rng, t0):
    f = bytearray(1932)
    f[0] = wf.SOF
    f[1:3] = struct.pack("<H", 1928)
    f[3] = wf.crc8(bytes(f[1:3]))
    f[4] = wf.T_RAW
    f[5] = 11
    f[7:11] = struct.pack("<I", counter)
    f[11:15] = struct.pack("<I", unix)
    for slot in range(4):
        base = 17 + 425 * slot
        lvl = levels[slot]
        if lvl is None:
            continue
        f[base + 1] = 50
        dc, amp = lvl
        for lane in range(2):
            for i in range(50):
                t = t0 + (i / FS)
                v = dc + amp * math.sin(2 * math.pi * 1.2 * t + lane * 0.2) + rng.gauss(0, amp * 0.15)
                struct.pack_into("<i", f, SLOT_OFFSET[slot] + 200 * lane + 4 * i, int(v))
    f[1928:1932] = struct.pack("<I", zlib.crc32(bytes(f[4:1928])) & 0xFFFFFFFF)
    return bytes(f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--seconds", type=int, default=180)
    ap.add_argument("--lit", default="green,red,ir")
    ap.add_argument("--drop-every", type=int, default=0, help="leave out every n-th frame, to exercise gap handling (0 = none)")
    a = ap.parse_args()
    lit = set(a.lit.split(","))
    levels = [(150000, 4000) if "green" in lit else None, (52000, 400) if "red" in lit else None,
              (250000, 1500) if "ir" in lit else None, (30000, 0) if "aux" in lit else None]
    rng = random.Random(1)
    with open(a.out, "wb") as out:
        for k in range(a.seconds):
            if a.drop_every and k % a.drop_every == 5:
                continue
            f = light_frame(1000 + k, 1_700_000_000 + k, levels, rng, k * 0.9614)
            out.write(struct.pack(">qi", (1_700_000_000 + k) * 1000, len(f)) + f)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
