# WHOOP 4.0 optical channels: notes, protocol documentation and tools

Independent notes on how the red and infrared light channels of one WHOOP 4.0 strap can be switched on and read over Bluetooth Low Energy, what the data looks like, and what could not be shown. Everything here comes from observing one strap that the author owns, with code written for this purpose. The author is not affiliated with WHOOP.

## What is in this folder

| Path | Content |
|---|---|
| `docs/01-framing-and-bluetooth.md` | BLE service, frame envelope, CRC rules, reply codes |
| `docs/02-optical-frame.md` | Byte layout of the 1932-byte light frame, slots, lanes, sampling |
| `docs/03-enabling-red-and-infrared.md` | Commands 61, 62, 63, 81, 82 and 107, the channel map found by toggling, the sequence used, cautions |
| `docs/04-measurements-and-negative-results.md` | Measurements with evidence labels, and what did not work |
| `docs/05-reproduce.md` | How to repeat the work on your own strap |
| `docs/field-map-4.0.md` | Byte map of the other frame types of the same strap |
| `tools/whoopframe.py` | Builds and verifies frames, splits a byte stream (standard library only) |
| `tools/decode_capture.py` | Reads a capture file, summarises it, writes one CSV per lit channel (standard library only) |
| `tools/channel_report.py` | Rough per-minute check of whether a channel carries a pulse (needs numpy) |
| `tools/make_synthetic_capture.py` | Writes an invented capture for tests |
| `tests/test_tools.py` | Unit tests, using only invented data and four frames from the author's own app |

Run the tests with `python -m unittest discover -s tests`.

## Status of the claims

- Verified on the author's strap: the frame layout, the channel map (AFE channels 2 and 4 switch the red and infrared slots), the command sequence, the pulse in the green slot, and the agreement of the pulse rate read from it with the strap's own heart rate (26 of 27 minutes within 5 beats/min).
- Not shown: a usable red or infrared pulse for health estimates, oxygen saturation, or any other health measure. See `docs/04-measurements-and-negative-results.md`.
- Inferred only: the wavelength of the "infrared" slot and the LED numbering.

## What is deliberately not here

No firmware image, no decompiled or disassembled vendor code, no patched images, no account data or tokens, no device identifiers, and no recordings of any person. The documentation describes behaviour seen from outside the device. Community projects document overlapping parts of the protocol (for example command numbers 61 and 62); where this work depends on them it is marked with the evidence label C.

## Use and responsibility

These notes are provided as they are, without warranty. Writing settings to a device can change its behaviour and use more battery; use them only on a device you own. Check the law that applies to you and the terms of use of the device before reverse engineering it or publishing results; this repository does not give legal advice.

## Licence

MIT, see `LICENSE`. It covers the code and the documentation.

## How to cite

If you use these notes or tools in research, please cite them. GitHub shows a "Cite this repository" button that reads `CITATION.cff`. Plain text versions:

APA 7:

> Ziva Lab z.s. (2026). *WHOOP 4.0 optical channels: Notes, protocol documentation and tools* (Version 0.1.0) [Computer software]. GitHub. https://github.com/ZivaLab/whoop4-optical-notes

BibTeX:

```bibtex
@software{ziva_lab_whoop4_optical_notes_2026,
  author  = {{Ziva Lab z.s.}},
  title   = {{WHOOP} 4.0 optical channels: Notes, protocol documentation and tools},
  year    = {2026},
  version = {0.1.0},
  url     = {https://github.com/ZivaLab/whoop4-optical-notes}
}
```

The repository has no digital object identifier (DOI) yet.
