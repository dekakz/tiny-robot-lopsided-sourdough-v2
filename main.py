#!/usr/bin/env python3
"""Write the entry picture to /output/entry.png.

The picture (a tiny flour-dusted robot proudly hoisting a hilariously
lopsided sourdough loaf three times its size) is bundled beside this
script as entry.jpg: a 1024x1024 JPEG, well under the 1 MiB gate.
The gate accepts whole PNG or JPEG bytes at /output/entry.png, so the
program copies the bundled bytes verbatim after sanity checks.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.jpg")
DEST = "/output/entry.png"
MAX_BYTES = 1024 * 1024
WANT = 1024


def jpeg_size(data):
    """Return (width, height) parsed from JPEG SOF markers, or None."""
    if data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            return None
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        seg_len = struct.unpack(">H", data[i + 2 : i + 4])[0]
        i += 2 + seg_len
    return None


def main():
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        sys.exit(f"entry.jpg is {len(data)} bytes, over the 1 MiB gate")
    size = jpeg_size(data)
    if size != (WANT, WANT):
        sys.exit(f"entry.jpg is {size}, want {(WANT, WANT)}")
    if data[-2:] != b"\xff\xd9":
        sys.exit("entry.jpg is truncated: no JPEG end-of-image marker")
    os.makedirs(os.path.dirname(DEST), exist_ok=True)
    with open(DEST, "wb") as fh:
        fh.write(data)
    print(f"wrote {DEST}: {len(data)} bytes, {WANT}x{WANT} JPEG")


if __name__ == "__main__":
    main()
