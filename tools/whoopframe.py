"""Framing of the WHOOP 4.0 Bluetooth protocol, written from observation of one strap.

Frame layout (little-endian):
  0      0xAA start marker
  1-2    length L; the frame is L + 4 bytes long
  3      CRC-8 of bytes 1-2 (polynomial 0x07, initial value 0, no reflection)
  4      frame type (35 command, 36 reply, 40 live heart rate, 43 live raw, 47 history, 48 event, 49 sync marker, 50 console)
  5..    type specific content, padded with zeros to a multiple of 4 bytes in commands
  L..L+3 CRC-32 (zlib / IEEE) of bytes 4 .. L-1

A command frame is: type 35, byte 5 sequence number, byte 6 command number, payload from byte 7.
"""
import struct
import zlib

SOF = 0xAA
T_CMD, T_RSP, T_RT, T_RAW, T_HIST, T_EVENT, T_SYNC, T_CONSOLE = 35, 36, 40, 43, 47, 48, 49, 50

# command numbers used for the optical work (see docs/03-enabling-red-and-infrared.md)
C_SET_AFE, C_GET_AFE = 61, 62
C_STREAM_R10_R11 = 63
C_RAW_START, C_RAW_STOP = 81, 82
C_OPTICAL = 107

AFE_SETTING_ENABLE = 13


def crc8(data: bytes) -> int:
    c = 0
    for b in data:
        c ^= b
        for _ in range(8):
            c = ((c << 1) ^ 0x07) & 0xFF if c & 0x80 else (c << 1) & 0xFF
    return c


def build_command(seq: int, cmd: int, payload: bytes = b"") -> bytes:
    inner = (3 + len(payload) + 3) & ~3          # type, seq, cmd and payload, padded to 4-byte blocks
    length = inner + 4
    f = bytearray(length + 4)
    f[0] = SOF
    f[1:3] = struct.pack("<H", length)
    f[3] = crc8(bytes(f[1:3]))
    f[4] = T_CMD
    f[5] = seq & 0xFF
    f[6] = cmd & 0xFF
    f[7:7 + len(payload)] = payload
    f[4 + inner:4 + inner + 4] = struct.pack("<I", zlib.crc32(bytes(f[4:4 + inner])) & 0xFFFFFFFF)
    return bytes(f)


def verify(frame: bytes) -> bool:
    if len(frame) < 11 or frame[0] != SOF:
        return False
    (length,) = struct.unpack_from("<H", frame, 1)
    if length < 7 or len(frame) < length + 4 or frame[3] != crc8(frame[1:3]):
        return False
    (crc,) = struct.unpack_from("<I", frame, length)
    return crc == zlib.crc32(frame[4:length]) & 0xFFFFFFFF


def afe_payload(channel: int, setting: int, value: int = 0) -> bytes:
    """12-byte payload of commands 61 (set) and 62 (get): channel, setting, value as unsigned 32-bit numbers."""
    return struct.pack("<III", channel, setting, value)


def split_stream(data: bytes):
    """Yield every valid frame found in a byte stream, skipping bytes that do not start one."""
    p = 0
    while p + 11 <= len(data):
        if data[p] != SOF:
            p += 1
            continue
        (length,) = struct.unpack_from("<H", data, p + 1)
        if length < 7 or length > 4096 or data[p + 3] != crc8(data[p + 1:p + 3]) or p + length + 4 > len(data):
            p += 1
            continue
        frame = data[p:p + length + 4]
        if verify(frame):
            yield frame
            p += length + 4
        else:
            p += 1
