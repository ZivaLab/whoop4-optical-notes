# Switching the red and infrared channels on

With the default settings the strap lights only the green slot (and the auxiliary slot) in its light frames. Red and infrared slots are empty except during the strap's own blood oxygen measurement windows (V).

## Commands

| Number | Name used here | Payload | Evidence |
|---|---|---|---|
| 61 | Set AFE parameter | 12 bytes: channel (u32), setting (u32), value (u32) | V; the number and the 12-byte layout are also in community notes (C) |
| 62 | Get AFE parameter | the same 12 bytes; the reply carries the current value | V |
| 63 | Live stream of motion and light frames | 1 byte: 1 on, 0 off | V |
| 81 | Raw recording start | 5 bytes: 2, then the duration in ms (u32) | V |
| 82 | Raw recording stop | 1 byte: 1 | V |
| 107 | Optical mode | 2 bytes: 1, 1; sent before 63 and 81 in the author's app; its separate effect was not isolated | U |

Setting 13 is the channel enable. A set with value 1 enables the channel, 0 disables it; reading it back with command 62 returns the stored value (V).

## Channel map found by toggling

On a worn strap, channels were enabled and disabled while recording:

| AFE channel | Default | Effect when switched | Evidence |
|---|---|---|---|
| 1 | on | not toggled | |
| 2 | off | on: slot 1 (red) lights; off: it is silent | V |
| 3 | off | no change in any slot | V |
| 4 | off | on: slot 2 (infrared) lights; off: it is silent | V |
| 5, 6 | on | channel 6 toggled with no change in any slot | V for 6 |

## Sequence used

1. Wait for the wrist-on event (9). The strap does not stream light frames when it is off the wrist.
2. Send 61 with channel 2, setting 13, value 1. Wait 400 ms. Send 61 with channel 4, setting 13, value 1.
3. After about 900 ms send 107 (1, 1), then 63 (1), then 81 (2 and the duration).
4. Light frames of type 43 arrive about once per second. If none arrive within a few seconds, send 63 (1) again; the first command after an idle period was sometimes lost.
5. To stop: send 82 (1) and 63 (0), then write value 0 to channels 2 and 4 to return to the defaults.

With a recording order the strap also stores the light frames in its own memory while it is worn, and they come back through the normal history download (commands 22 and 23) as record 11 (V for short recordings). An order of 9 hours was accepted by the strap (V). A full night recorded without the phone connected and retrieved the next morning has not been confirmed yet (U). How long the strap can record in total was not measured; the strap reports 131,072 flash pages (C), and the page use per second was not established.

## Cautions

- Only the enable setting (13) of channels 2 and 4 was written. Other settings and values were not tried; the safe ranges are unknown (U).
- The extra LEDs raise power use. The battery cost was not measured (U).
- The settings persist in the strap until they are written again. Disable the channels after the test.
- Everything here was done on the author's own strap. Writing settings to a device can affect its behaviour and its warranty; do this only on a device you own and accept that risk.
