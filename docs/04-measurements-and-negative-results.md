# What was measured, and what did not work

All numbers come from one strap and one wearer (the author), recorded in December 2026. They describe the signal, not health.

## Which channels carry a pulse

| Check | Result | Evidence |
|---|---|---|
| Toggling test, worn, 461 frames (7.7 min), channels 2 and 4 switched | Slot 1 and slot 2 each lit in 368 of 461 frames; silent when their channel was off | V |
| Rough pulse check (`tools/channel_report.py`) on that capture, full minutes | Green: 2 of 6 checkable minutes pulse-like, about 70 to 77 beats/min; red: 1 of 5; infrared: 1 of 4; auxiliary: 0 of 7 | V for the counts |
| A pulse-shape model's quality gate (70 % of beats matching the average beat shape), toggling capture | No 60 s window passed on any channel (share of matching beats 0.17 to 0.19) | V |
| The same gate on the phone's stored history | Red and infrared: 0 clean minutes of 13 complete minutes (the same toggling test); green detector A: 27 clean minutes of 93 | V |
| Green detector A, the 27 clean minutes of the row above | All were minutes of wake, on one evening | V |
| Pulse rate read from those green minutes against the strap's own heart rate for the same minutes | Within 5 beats/min in 26 of 27 minutes | V |
| Polarity of the green pulse | Inverted (the signal had to be negated for a normal upstroke); the same in all 62 clean minutes of two other captures, read by someone else | V |

In short: the green channel gives a usable pulse on this wrist when the arm is still. Red and infrared are lit and show a pulse in some windows, but in the one test available no minute was clean enough to be used by a pulse-shape model. The red and infrared channels have not yet been recorded during sleep or at rest with the channel settings left unchanged.

## What this does not show

- **Oxygen saturation (SpO₂).** The strap reports its own SpO₂ value in history record 24, byte 86, during measurement windows (one window seen, not compared with a pulse oximeter, C and I). A ratio of the AC to DC of red over infrared in two clean 10 s windows was about 1.0; without calibration that is not an SpO₂ value. No SpO₂ claim is made.
- **Any health measure.** In a comparison of two recordings from the same evening, a pulse-shape value moved by about 6 points between resting states of 72 and 80 beats/min, so such values depend on the resting state of the wearer.
- **Other wavelengths or wrist positions.** Only this strap, this wrist, and one wearer were tested.

## Practical costs

- Phone storage: about 167 MB per day if every light frame is kept.
- The strap records light frames only while worn.
- The recording and the extra LEDs shorten battery life; the amount was not measured.
