"""Read a raw capture file and extract the optical channels of the WHOOP 4.0 light frame (kind 11, 1932 bytes).

Capture file format used by the author's app: a stream of records
    [int64 big-endian receive time in ms][int32 big-endian frame length][frame bytes]
Frames of type 43 (live) and 47 (history) are accepted; each frame is checked with its CRC-32.

Light frame layout (offsets in the whole frame, see docs/02-optical-frame.md):
  7-10   frame counter (u32)           11-14  unix time, s (u32)         15-16  sub-second, 1/32768 s (u16)
  17 + 425*k   slot k (k = 0..3): 25 byte description, then lane A (50 x int32) and lane B (50 x int32)
  description byte 1 = number of samples in the slot (50 when lit, 0 when off)

usage:  python decode_capture.py <capture.bin> [--csv out_dir]
Prints a summary; with --csv writes one CSV per lit channel (samples in time order, empty cells for missing frames).
"""
import argparse
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import whoopframe as wf  # noqa: E402

SLOT_OFFSET = (42, 467, 892, 1317)     # first byte of lane A of slots 0..3
SLOT_NAMES = ("slot0_green", "slot1_red", "slot2_infrared", "slot3_aux")  # LED roles: see docs, slot 2 is inferred
FRAME_LEN = 1932
SAMPLES = 50
FS = 50 / 0.9614                       # measured: 50 samples per 0.9614 s of strap time


def read_capture(path):
    """Yield (receive_ms, frame) for every complete record of a capture file."""
    with open(path, "rb") as fh:
        data = fh.read()
    p = 0
    while p + 12 <= len(data):
        ms, n = struct.unpack_from(">qi", data, p)
        p += 12
        if n <= 0 or p + n > len(data):
            break
        yield ms, data[p:p + n]
        p += n


def is_light_frame(f):
    return len(f) == FRAME_LEN and f[4] in (wf.T_RAW, wf.T_HIST) and f[5] == 11 and wf.verify(f)


def light_frames(path):
    """Light frames of a capture keyed by their counter (duplicates keep the first)."""
    out = {}
    for _, f in read_capture(path):
        if is_light_frame(f):
            out.setdefault(struct.unpack_from("<I", f, 7)[0], f)
    return out


def slot_lit(f, slot):
    return f[17 + 425 * slot + 1] == SAMPLES


def channel_samples(frames, slot, lane):
    """Samples of one slot and lane in counter order; None for frames that are missing or have the slot off."""
    if not frames:
        return []
    lo, hi = min(frames), max(frames)
    out = []
    for c in range(lo, hi + 1):
        f = frames.get(c)
        if f is None or not slot_lit(f, slot):
            out += [None] * SAMPLES
        else:
            out += list(struct.unpack_from("<50i", f, SLOT_OFFSET[slot] + 200 * lane))
    return out


def summary(frames):
    if not frames:
        return {"frames": 0}
    lo, hi = min(frames), max(frames)
    lit = [sum(1 for f in frames.values() if slot_lit(f, s)) for s in range(4)]
    return {"frames": len(frames), "counter_span": hi - lo + 1, "missing": hi - lo + 1 - len(frames), "lit_frames_per_slot": lit}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("capture")
    ap.add_argument("--csv", help="directory for one CSV per lit channel")
    a = ap.parse_args()
    frames = light_frames(a.capture)
    s = summary(frames)
    print("light frames:", s["frames"])
    if not frames:
        return 1
    print("counter span:", s["counter_span"], "missing:", s["missing"])
    for i, n in enumerate(s["lit_frames_per_slot"]):
        print(f"  {SLOT_NAMES[i]}: lit in {n} frames")
    if a.csv:
        os.makedirs(a.csv, exist_ok=True)
        for slot in range(4):
            if s["lit_frames_per_slot"][slot] == 0:
                continue
            for lane, tag in enumerate("AB"):
                xs = channel_samples(frames, slot, lane)
                path = os.path.join(a.csv, f"{SLOT_NAMES[slot]}_{tag}.csv")
                with open(path, "w", encoding="utf-8") as out:
                    out.write("sample,value\n")
                    for i, v in enumerate(xs):
                        out.write(f"{i},{'' if v is None else v}\n")
                print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
