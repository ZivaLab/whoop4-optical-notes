import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(os.path.dirname(HERE), "tools")
sys.path.insert(0, TOOLS)
import whoopframe as wf  # noqa: E402
import decode_capture as dc  # noqa: E402

# frames produced by the author's Android app for the same inputs (sequence number, command, payload)
VECTORS = [
    (7, 61, wf.afe_payload(2, 13, 1), "aa14000323073d020000000d000000010000000083c412f9"),
    (8, 62, wf.afe_payload(4, 13, 0), "aa14000323083e040000000d0000000000000000a8d47e4c"),
    (9, 81, bytes([2]) + (60000).to_bytes(4, "little"), "aa0c00fc2309510260ea000048d502a5"),
    (10, 82, bytes([1]), "aa0800a8230a52015a55de61"),
]


class Framing(unittest.TestCase):
    def test_crc8_check_value(self):
        self.assertEqual(wf.crc8(b"123456789"), 0xF4)

    def test_vectors(self):
        for seq, cmd, payload, hexed in VECTORS:
            f = wf.build_command(seq, cmd, payload)
            self.assertEqual(f.hex(), hexed)
            self.assertTrue(wf.verify(f))

    def test_corruption_detected(self):
        f = bytearray(wf.build_command(1, 62, wf.afe_payload(2, 13)))
        f[9] ^= 1
        self.assertFalse(wf.verify(bytes(f)))

    def test_split_stream_resyncs(self):
        a, b = wf.build_command(1, 62, wf.afe_payload(2, 13)), wf.build_command(2, 82, b"\x01")
        self.assertEqual(list(wf.split_stream(b"\x00\xaa\x01" + a + b"junk" + b)), [a, b])


class Capture(unittest.TestCase):
    def test_synthetic_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "c.bin")
            subprocess.run([sys.executable, os.path.join(TOOLS, "make_synthetic_capture.py"), path, "--seconds", "120", "--lit", "green,red", "--drop-every", "37"], check=True, capture_output=True)
            frames = dc.light_frames(path)
            s = dc.summary(frames)
            self.assertEqual(s["frames"], 120 - len(range(5, 120, 37)))
            self.assertEqual(s["missing"], len(range(5, 120, 37)))
            self.assertEqual(s["lit_frames_per_slot"], [s["frames"], s["frames"], 0, 0])
            xs = dc.channel_samples(frames, 1, 0)
            self.assertEqual(len(xs), 50 * s["counter_span"])
            self.assertEqual(sum(v is None for v in xs), 50 * s["missing"])

    def test_report_finds_the_synthetic_pulse(self):
        try:
            import numpy  # noqa: F401
        except ImportError:
            self.skipTest("numpy not installed")
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "c.bin")
            subprocess.run([sys.executable, os.path.join(TOOLS, "make_synthetic_capture.py"), path, "--seconds", "400", "--lit", "green"], check=True, capture_output=True)
            out = subprocess.run([sys.executable, os.path.join(TOOLS, "channel_report.py"), path], check=True, capture_output=True, text=True).stdout
            self.assertIn("slot0_green lane A", out)
            self.assertIn("72 beats/min", out)


if __name__ == "__main__":
    unittest.main()
