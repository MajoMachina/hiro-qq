import time
from collections.abc import Awaitable
from hashlib import md5, sha1
from io import BytesIO
from typing import Any, BinaryIO


def calc_file_hash_and_length(*files: BinaryIO, bs: int = 262144) -> tuple[bytes, bytes, int]:
    fm, fs, length = md5(), sha1(), 0
    for f in files:
        try:
            if isinstance(f, BytesIO):
                pos = f.tell()
                with f.getbuffer() as view:
                    if pos:
                        with view[pos:] as chunk:
                            fm.update(chunk)
                            fs.update(chunk)
                            length += len(chunk)
                    else:
                        fm.update(view)
                        fs.update(view)
                        length += len(view)
            else:
                while bl := f.read(bs):
                    fm.update(bl)
                    fs.update(bl)
                    length += len(bl)
        finally:
            f.seek(0)
    return fm.digest(), fs.digest(), length


def itoa(i: int) -> str:  # int to address(str)
    signed = False
    if i < 0:
        signed = True
    return ".".join([str(p) for p in i.to_bytes(4, "big", signed=signed)])


async def timeit(func: Awaitable) -> tuple[float, Any]:
    start = time.time()
    result = await func
    return time.time() - start, result
