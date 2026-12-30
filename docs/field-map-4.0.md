# WHOOP 4.0 field map

Strap firmware 41.17.6.0 (MAXIM) and 17.2.2.0 (NORDIC). Data: one strap, one wearer, recorded on 2026-12-23. Offsets are counted from the first byte of the frame. Multi-byte values are little-endian.

**Not every field is understood.** The fields listed under "unknown" could not be explained from the recorded data.

Evidence labels:

- **V**: verified on this strap against a second signal, a command or an exact copy elsewhere.
- **C**: taken from community work (the noop_forge project, mostly one strap) and not independently checked here.
- **I**: inferred from the data; plausible but not proven.
- **U**: unknown.

Abbreviations: heart rate (HR), R-R interval (RR), photoplethysmography (PPG), light-emitting diode (LED), inertial measurement unit (IMU), cyclic redundancy check (CRC), oxygen saturation (SpO₂).

## Frame envelope (all types)

| Bytes | Meaning | Evidence |
|---|---|---|
| 0 | Start marker 0xAA | V |
| 1-2 | Length; frame size is this value plus 4 | V |
| 3 | CRC-8 of the length | V |
| 4 | Frame type: 36 reply, 40 live HR, 43 live raw, 47 history, 48 event, 49 sync marker, 50 console | V |
| 5 | History records: record version. Other types: sequence number | V |
| last 4 | CRC-32 | V |

## History record 24 (104 bytes, one per second)

| Bytes | Meaning | Evidence |
|---|---|---|
| 6 | Always 0x05 | U |
| 7-10 | Record counter | V |
| 11-14 | Unix time, s | V |
| 15-16 | Fraction of a second, 1/32768 s | V |
| 17 | Flag bits. Bit 7 almost always set; rare bits coincide with poor signal | U |
| 18 | Flag bits. Bit 2 is set exactly when bytes 72-73 ≥ 1.049 × bytes 68-69 (25,568 of 25,571); bit 6 matches bit 2 in every record; bits 3 and 7 appear only when bit 2 is clear; bit 4 unknown | V for the rule, I for "skin contact" |
| 19-20 | Coarse skin temperature, °C × 10, in 1 °C steps | V |
| 21 | HR, beats/min | V |
| 22 | Number of RR values that follow (0-4) | V |
| 23-30 | Up to four RR intervals, ms | V (level agrees with HR; not checked beat by beat) |
| 31-32 | Signal processing flags; high values of byte 31 (bits 6, 7) occur when still. Bit 0 of byte 32 equals bit 0 of byte 84 | U apart from the copy |
| 33 and low four bits of 34 | A changing number with a roughly 5 s cycle at rest. No link found with motion, HR, RR, temperature or the raw light signal | U |
| 34, bits 5-6 | **The strap's own automatic sleep state** (0 wake, 1 still, 2 asleep, 3 up). Equals byte 84 bits 4-5 in 99.3 % of records before manual sleep mode was used and 1.4 % during it | V |
| 34, bit 7 | Rare flag | U |
| 35 | Beat detection confidence, 255 is best | C |
| 36-39 | Motion intensity (float); equals the motion value of record 25 | V |
| 40-51 | Gravity vector x, y, z in g (floats); length about 1.01 g | V |
| 52-55 | The low 16 bits of the motion intensity (bytes 36-39) from about 3 s earlier, read as a signed whole number and stored as a float. It equals the value 3 s earlier in 72.7 % of records and 2-4 s earlier in 79.8 % (28,359 records). It adds no new information; probably a firmware leftover | V for the copy, U for the other 20 % and its purpose |
| 56-67 | Exact copy of bytes 40-51 | V |
| 68-69 | Slow reference level for bytes 72-73 | I |
| 70-71 | Slow baseline that follows bytes 74-75 | I |
| 72-73 | Fast signal that drops to the level of bytes 68-69 when the flag in byte 18 clears; maybe a capacitive skin sensor | I |
| 74-75 | Second signal of the same kind | I |
| 76-77 | Skin temperature, °C × 10 (absolute accuracy not checked) | V |
| 78-79 | Optical setting for LED slot 1: byte 79 bits 0-3 give the drive preset of the next second; higher bits give the range code of each lane | V |
| 80-81 | Same for slot 2. Preset 12 means off; preset 7 appears during SpO₂ windows | V |
| 82-83 | Same for slot 3 | V |
| 84, bits 4-5 | Sleep state as reported (includes the manual override) | V |
| 84, bits 0, 2, 3 | Flags | U |
| 85, 87, 88, 90, 94-99 | Zero in every record | U (never used here) |
| 86 | SpO₂ during a measurement window (77-100 %), otherwise a status code or 0. One window seen here; not compared with a pulse oximeter | C, I |
| 89 | Updated every 2 s, only while the state is "wake" (0-127). Weakly related to movement | U |
| 91 | 0x01 normally, 0x80 in 1.3 % of records, all while awake | U |
| 92-93 | Step-like counter since the last restart | C (counts arm shaking too) |
| 100-103 | CRC-32 | V |

The names "red" (bytes 68-69), "IR" (70-71), "ambient" (74-75), "respiration" (80-81), "signal quality" (82-83), "skin temperature" (72-73) and "skin contact" (55) used by older decoders are wrong for this firmware.

## History record 9 (80 bytes)

Bytes 0-67 have the layout of record 24 (HR, RR, flags, motion, gravity, copy). Bytes 68-75 are zero; 76-79 are the CRC-32. Matches record 24 of the same second in 96-97 % of cases. (V)

## History record 25 (84 bytes, green PPG burst)

Bursts of 40 records (40 s) every 19 min 52 s.

| Bytes | Meaning | Evidence |
|---|---|---|
| 6 | Constant | U |
| 7-16 | Counter and time, as in record 24 | V |
| 17-18 | Burst number (goes up by one per burst) | V |
| 19-22 | Light level of the pulse lane (matches record 11 slot 1 lane A, ratio 0.999) | V |
| 23-70 | 24 green PPG samples (24 Hz), signed 16-bit | V |
| 71-74 | Motion intensity (identical to record 24) | V |
| 75-76 | Optical setting, identical to record 24 bytes 78-79 (192 of 192) | V |
| 77, 78 | Two 0/1 flags | U |
| 79 | Zero | U |
| 80-83 | CRC-32 | V |

## History record 19 (184 bytes, only with the R19 feature flags on)

Byte 17 selects the sub-type.

| Sub-type | Bytes | Meaning | Evidence |
|---|---|---|---|
| 4 | 19-22 | Light level of the pulse lane | V |
| 4 | 23-118 | 48 green PPG samples (one continuous 48 Hz channel) | V |
| 4 | 119-120 | Varying number | U |
| 4 | 121-124 | Copy of record 24 bytes 31-34 | V |
| 4 | 125-140 | Motion intensity and gravity | V |
| 4 | 141-142 | Optical setting (record 24 bytes 78-79) | V |
| 4 | 143-179 | Two sections starting with bytes AA 0F | U |
| 6 | 19-20 | Section marker AA 0F | I |
| 6 | 21 | Record 24 byte 89 | V |
| 6 | 22-171 | Accelerometer, 25 samples each of x, y, z (25 Hz), 1/4096 g | V |
| 6 | 172-174 | Three small numbers | U |
| 6 | 175-179 | Zero | U |

## History record 10 and live raw frame R10 (1928 bytes, motion)

| Bytes | Meaning | Evidence |
|---|---|---|
| 6-16 | As record 24 | V |
| 17-85 | Same content as record 24 bytes 17-75, partly at shifted positions (flags, HR, RR, motion, gravity, the four slow words) | V |
| 86-88 and 689-691 | Section headers (03 01 for accelerometer, 05 01 for gyroscope) and the number of samples in that second (99-102) | I |
| 89-688 | Accelerometer x, y, z, 100 samples each, 1/4096 g | V |
| 692-1291 | Gyroscope x, y, z, 100 samples each, 0.061 degrees/s per count | C |
| 1292-1296 and 1299-1494 | Constant in every record | U |
| 1297-1298 | Step-like counter (record 24 bytes 92-93) | V |
| 1495-1519 | Optical slot description with all LED drives at zero | V |
| 1520-1919 | Two lanes of 50 samples taken with the LEDs off, so ambient or dark level | I |
| 1920 | 49 in every record; battery level was 49 % at the time | U |
| 1921-1922 | Skin temperature (record 24 bytes 76-77), 1,221 of 1,221 | V |
| 1923 | Zero | U |

## History record 11 and live raw frame R11 (1932 bytes, light)

Four slots of 425 bytes start at byte 17. Each has a 25-byte description, then lane A (50 signed samples in 4 bytes each) and lane B (the same).

| Description byte | Meaning | Evidence |
|---|---|---|
| 0 | Zero | U |
| 1 | Samples in this slot (50 on, 0 off) | V |
| 2-10 | Three entries: LED number (1 byte) and drive (2 bytes) | V for drive, C/I for LED numbering |
| 11-17 and 18-24 | Per lane: channel number (1 byte), a 4-byte setting (16 or 32), a 2-byte range or offset code (800, 1600, 2400 in slot 1; mirrored in record 24) | V for the code, U for what the 4-byte setting does |

Slot 1 drives LEDs 4, 5 and 1 together (pulse signal; taken to be the three green LEDs). Slots 2 and 3 are set up for LEDs 3 and 2 but record no samples outside SpO₂ windows; they are probably red and infrared, and which is which is unknown. Slot 4 drives LED 2 weakly. Bytes 1717-1927 are zero apart from byte 1719 (value 1).

## Live HR frame (type 40)

| Bytes | Meaning | Evidence |
|---|---|---|
| 6-9 | Unix time | C |
| 10-11 | Fraction of a second | C |
| 12 | HR | V |
| 13 and following | RR count and values | C |

## Event frame (type 48)

| Bytes | Meaning | Evidence |
|---|---|---|
| 6 | Event number | V |
| 8-11 | Unix time | V |
| 12-13 | Fraction of a second | V |
| 14-15 | Payload length | V (matches console frames) |
| 16 onwards | Payload | See the event payload table |

Event numbers (community list): 3 battery level, 7/8 charging on/off, 9/10 wrist on/off, 11/12 Bluetooth up/down, 14 double tap, 15 boot, 16 clock set, 17 temperature level, 32 capacitive touch, 33/34 live HR on/off, 46/47 raw collection on/off, 56/57/59 alarm set/fired/cleared, 60 vibration.

## Sync marker frame (type 49)

| Byte 6 | Fields | Evidence |
|---|---|---|
| 1 start | 7-10 time, 11-12 fraction, 25-40 MAXIM firmware version; 13-24 and 41-42 unknown (6, 16, 2 and 1544 here) | V for time and version, U for the rest |
| 2 end of chunk | 7-10 time, 11-12 fraction, 13-16 a small number (0-72), 17-20 position to acknowledge (matches the console's "Trim"), 21-24 value 17 | V for time and position, U for the rest |
| 3 complete | 7-10 time, 11-12 fraction, 13-14 zero | V |

## Console frame (type 50)

Same header as events (event number 2): 8-11 time, 12-13 fraction, 14-15 payload length, 16 value 1, then plain text. (V)

## Command reply (type 36)

Byte 6 is the command, byte 7 the sequence number of the request, byte 8 the result (0 failed, 1 done, 2 pending, 3 unsupported); data starts at byte 9. (V)

Offsets are frame offsets. All replies below were captured on this strap.

| Command | Data | Evidence |
|---|---|---|
| 2 highest protocol version | Unsupported | V |
| 7 version | 9 value 1; 10-25 MAXIM version; 26-41 NORDIC version; further number groups (3.5.0.0, 3.12.1.0, 1544) | V for the two versions, U for the rest |
| 10 set clock, 23 history acknowledge | Result only | V |
| 11 get clock | 9-12 Unix time; 13-14 fraction of a second | V |
| 22 send history, 63 live stream | "Pending" reply | V |
| 26 battery | 9-10 battery, % × 10 | V |
| 34 stored data range | 18-21 write page; 22-25 acknowledged page; 30-33 flash size in pages (131,072); 26-29 value 17; three times at the end (stored range); 10-17 and 34-53 unknown | C for the pages, V for flash size matching the community value, U for the rest |
| 35 hello | 10-11 battery, 15-18 time, 23 onwards serial number and a device identifier, then version groups; other bytes unknown | V for battery and time, I for identifiers, U otherwise |
| 40, 42, 44 LED drive, amplifier gain, bias | All zero | V that they read zero, U why |
| 67 get alarm | 9 value 1; 10-13 alarm time (0 when none); last bytes unknown | V for the time, U for the rest |
| 76 advertising name, 80 vibration pattern | A few bytes, not decoded | U |
| 84 body location (request payload 01) | 9 value 1; 10 location (1 = wrist); 11 value 255, probably confidence; 12 value 1, probably worn | V for wrist, I for the rest |
| 124, 125 research capture; 153, 154 persistent record types | Unsupported on this strap | V |
| 98 extended battery | 14-15 battery voltage, mV (3,887 mV at 48 %); 10-13 two negative numbers, perhaps current; remaining values unknown | C for voltage, I for current, U for the rest |
| 141, 145, 151 | Unsupported | V |

## Event payloads

Captured on this strap: events 3, 11, 12, 16, 56, 59 and 63. Events 11, 12, 16 and 59 carry no payload.

| Event | Payload (frame offsets) | Evidence |
|---|---|---|
| 3 battery level | 16 value 2; 17-18 battery, % × 10 (48.0 %); 21-22 voltage, mV (3,888); 26 charging (0); other bytes unknown | V for battery and voltage, C for charging |
| 56 alarm set | 16 value 1; 17-20 alarm time; 21-22 fraction of a second; 23 value 0x10 | V for the time, U for the rest |
| 63 extended battery | Same layout as reply 98: voltage 3,888 mV; two negative numbers, perhaps current; rest unknown | C for voltage, U for the rest |
| 29 condition report | 16-19 history pages not yet acknowledged; 20-21 the same as a share of flash in 0.1 %; 22-23 battery; 25 charging; 26 worn; 24 and 27 unknown | C, not received here |
| 32 wear detector report | 16 previous state; 17 new state (3 = off the body); 18 reason code; 19-21 optical inputs (infrared near, infrared ratio, ambient); 22 capacitive touch; 38-39 state count; 44-47 a decimal number | C, not received here |

## Switches this strap has

The strap lists these feature flags: general_ab_test, sigproc_10_sec_dp, enable_r19_packets (and v2 to v6), enable_write_r24_packets, enable_write_r25_packets, enable_capsense_wear_detect, enable_false_step_detection, wear_detect_bias. Its only device setting is sigproc_wear_detect. It was 0 (off); it was set to 1 on 2026-12-25 with command 119 (payload 01, name padded to 32 bytes, value as ASCII padded to 32 bytes) and reads back 1. Write 0 the same way to restore it. The infrared, sleep and collection switches described for newer straps are not in the list. (V)

## What would resolve the unknowns

- **Controlled tests while recording:** take the strap off, touch the back, tap, shake, walk a counted number of steps, charge it. These target bytes 18, 68-75, 89, 91 and 92.
- **A real night:** shows how the sleep state, SpO₂ windows and LED slots 2 and 3 behave.
- **A pulse oximeter** worn alongside, to check byte 86.
- **Strap firmware:** needed for byte 33, the purpose of bytes 52-55 and the unused flag bits. No image could be obtained.
