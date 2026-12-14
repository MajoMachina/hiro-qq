import struct
from typing import BinaryIO

from hiro.pb.highway.head import HighwayTransRespHead


def write_frame(head: bytes, body: bytes) -> bytes:
    buf = bytearray()
    buf.append(0x28)
    buf += struct.pack("!II", len(head), len(body))
    buf += head
    buf += body
    buf.append(0x29)
    return bytes(buf)


def read_frame(
    reader: BinaryIO,
) -> tuple[HighwayTransRespHead, bytes]:
    frame = reader.read()
    if len(frame) < 10 or frame[0] != 0x28 or frame[-1] != 0x29:
        raise ValueError("Invalid Highway frame")

    hl, bl = struct.unpack("!II", frame[1:9])
    expected_len = 9 + hl + bl + 1
    if len(frame) != expected_len:
        raise ValueError("Invalid frame length", expected_len, len(frame))

    head = frame[9 : 9 + hl]
    body = frame[9 + hl : 9 + hl + bl]
    return HighwayTransRespHead.decode(head), body
