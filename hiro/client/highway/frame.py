import struct
from typing import BinaryIO

from hiro.pb.highway.head import HighwayTransRespHead


def write_frame(head: bytes, body: bytes) -> bytes:
    return b"".join(
        (
            b"\x28",
            struct.pack("!II", len(head), len(body)),
            head,
            body,
            b"\x29",
        )
    )


def read_frame(
    reader: BinaryIO | bytes | bytearray | memoryview,
) -> tuple[HighwayTransRespHead, bytes]:
    frame = reader if isinstance(reader, (bytes, bytearray, memoryview)) else reader.read()
    if len(frame) < 10 or frame[0] != 0x28 or frame[-1] != 0x29:
        raise ValueError("Invalid Highway frame")

    hl, bl = struct.unpack("!II", frame[1:9])
    expected_len = 9 + hl + bl + 1
    if len(frame) != expected_len:
        raise ValueError("Invalid frame length", expected_len, len(frame))

    if isinstance(frame, bytes):
        head = frame[9 : 9 + hl]
        body = frame[9 + hl : 9 + hl + bl]
    else:
        head = bytes(frame[9 : 9 + hl])
        body = bytes(frame[9 + hl : 9 + hl + bl])
    return HighwayTransRespHead.decode(head), body
