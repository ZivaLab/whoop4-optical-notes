# The light frame (record 11, 1932 bytes)

The strap sends light measurements as frames of type 43 while a live stream runs, and stores the same frame as history record 11 (type 47) when a recording is active. The layout is the same. One frame arrives about every 0.96 s of strap time.

## Layout

| Bytes | Meaning | Evidence |
|---|---|---|
| 0-6 | Envelope (see `01-framing-and-bluetooth.md`); byte 5 is 11 for the light frame and 10 for the motion frame | V |
| 7-10 | Frame counter (u32) | V |
| 11-14 | Unix time of the frame, s (u32) | V |
| 15-16 | Sub-second part, 1/32768 s (u16); same position and unit as in record 24 | I |
| 17 + 425 k | Slot k, k = 0 to 3, 425 bytes each | V |
| 1928-1931 | CRC-32 | V |

Each slot has a 25-byte description followed by two lanes (detectors) of 50 samples each, 4 bytes per sample, signed little-endian:

| Slot byte | Meaning | Evidence |
|---|---|---|
| 0 | Zero | U |
| 1 | Number of samples in the slot: 50 when the slot is lit, 0 when it is off | V |
| 2-10 | Three entries of LED number (1 byte) and drive (2 bytes) | V for the drive, C and I for the LED numbering |
| 11-24 | Per lane: channel number, a 4-byte setting, a 2-byte range code | V for the range code, U for the setting |
| 25 and on | Lane A, 50 samples, then lane B, 50 samples | V |

The first sample of lane A of slot k is at frame offset 42, 467, 892 or 1317. In the author's notes the slots are sometimes numbered from 1 (slot 1 = offset 42); in these documents they are numbered from 0.

## What the slots are

| Slot (from 0) | Offset | LED role | Evidence |
|---|---|---|---|
| 0 | 42 | Green. LEDs 4, 5 and 1 are driven together; on by default | V that it carries a pulse, I that the three LEDs are the green ones |
| 1 | 467 | Red. LED 3. The red LED is visible when AFE channel 2 is on, and the slot goes silent when channel 2 is off | V |
| 2 | 892 | Infrared. LED 2. Needs AFE channel 4; switching channel 4 off silences the slot. The LED is invisible. The level is about 250,000 counts against about 52,000 for red | V for the channel link, I for the wavelength |
| 3 | 1317 | Auxiliary. LED 2 driven weakly, always on. No pulse found | I |

AFE means analog front end, the chip that drives the LEDs and reads the photodiodes (named MAX86171 in community notes, C).

Both lanes of the green slot sit under the same LED group, so lane A and lane B are two detectors of one wavelength, not two wavelengths (V; an earlier reading of the lanes as red and infrared was retracted).

## Sampling and levels

- 50 samples per frame and slot, measured as 50 samples per 0.9614 s of strap time, about 52.0 Hz (V).
- Values are 32-bit integers; 524,287 (2¹⁹ - 1) appears as a saturated reading (V that it appears, I that it is the converter limit).
- Missing frames are visible as gaps in the frame counter. In a 7.7 min capture over a local Bluetooth link no frame was missing (V).

## Motion frame (record 10, 1928 bytes)

Accelerometer x, y, z, 100 samples per second each at 1/4096 g, from byte 89; gyroscope from byte 692 (C). The light frame and the motion frame arrive as a pair every second during a live stream. Details in `field-map-4.0.md`.

## History storage on the phone side

One light frame per second is 1932 bytes, about 167 MB per day if every second is stored. The author's app keeps only frames in which the red or infrared slot is lit, plus one frame every 10 minutes to see the settings.
