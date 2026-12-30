# Trying this on your own strap

You need a WHOOP 4.0 that you own, a way to talk BLE (any BLE central library works) and Python 3.9 or later. numpy is needed only for `channel_report.py`.

1. Remove the strap from other programs' Bluetooth lists and connect to the service in `01-framing-and-bluetooth.md`.
2. Build commands with `tools/whoopframe.py` (`build_command`, `afe_payload`) and write them to the command characteristic. Check replies with `verify`.
3. Follow the sequence in `03-enabling-red-and-infrared.md` while the strap is on your wrist. Store every incoming frame in the capture format described in `tools/decode_capture.py`: `[int64 big-endian receive time in ms][int32 big-endian length][frame]`.
4. Summarise the capture: `python tools/decode_capture.py capture.bin --csv out_dir`.
5. Check which channels carry a pulse: `python tools/channel_report.py capture.bin`. Keep the arm still on a table for the recording; moving gives false results. Compare the rates with the heart rate the strap reports for the same minutes. The tool is a screening aid; it does not detect saturation of a single beat or the polarity.
6. Switch channels 2 and 4 off again when you are done.

Without a strap you can run the tests, which use an invented signal: `python -m unittest discover -s tests`.

If you find a different layout on another firmware version or on the WHOOP 5.0, please document it separately; the numbers here are for the 4.0 only (firmware versions are listed in `field-map-4.0.md`).
