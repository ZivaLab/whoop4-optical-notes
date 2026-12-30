# Framing and Bluetooth access (WHOOP 4.0)

Evidence labels used in these notes: **V** verified on the author's strap against a second signal, a command or an exact copy elsewhere; **C** taken from community work and not independently checked; **I** inferred from data, plausible but not proven; **U** unknown.

## Bluetooth Low Energy (BLE) service

| Item | Value | Evidence |
|---|---|---|
| Service | `61080001-8d6d-82b8-614a-1c8cb0f8dcc6` | V |
| Command characteristic (write) | `61080002-8d6d-82b8-614a-1c8cb0f8dcc6` | V |
| Notification characteristics | `61080003-...`, `61080004-...`, `61080005-...` (same base) | V that notifications arrive on them; which frame types use which was not mapped |

Connection attempts failed or timed out while another app was bonded to the strap; removing the strap from the other app's Bluetooth device list first is advisable (I).

Notifications are shorter than a frame. A frame must be reassembled from consecutive notifications before it is checked (V). `tools/whoopframe.py` contains a stream splitter that resynchronises on the start marker.

## Frame layout

All numbers are little-endian.

| Bytes | Meaning | Evidence |
|---|---|---|
| 0 | Start marker `0xAA` | V |
| 1-2 | Length L; the frame is L + 4 bytes long | V |
| 3 | CRC-8 of bytes 1-2: polynomial 0x07, initial value 0, no reflection, no final XOR (the check value of `123456789` is `0xF4`) | V |
| 4 | Frame type: 35 command, 36 reply, 40 live heart rate, 43 live raw, 47 history, 48 event, 49 sync marker, 50 console | V |
| 5 and on | Type specific content | V |
| L to L+3 | CRC-32 (the zlib / IEEE variant) of bytes 4 to L-1 | V |

Command frames (type 35) carry a sequence number in byte 5, the command number in byte 6 and the payload from byte 7. The content from byte 4 to the CRC is zero padded to a multiple of 4 bytes (V).

Reply frames (type 36): byte 6 is the command, byte 7 the sequence number of the request, byte 8 the result (0 failed, 1 done, 2 pending, 3 unsupported), data from byte 9 (V).

`tests/test_tools.py` contains four complete command frames, produced by the author's Android app, that the Python tool reproduces byte for byte.

## Events used here

| Event | Number | Meaning |
|---|---|---|
| Wrist on | 9 | The strap detected that it is worn |
| Wrist off | 10 | The strap detected that it was taken off |

Optical frames are produced only while the strap is worn (V). A command that would override the wear state (number 148 in community lists) returned "unsupported" (result 3) on this strap (V).

Other details of the envelope and the history records are in `field-map-4.0.md`.
