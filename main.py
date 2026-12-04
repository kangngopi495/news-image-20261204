"""Entry point for the news-image-20261204 make.fun entry.

Renders the broadsheet through make_image.py (standard library only, no
network access), checks the PNG thoroughly, and writes exactly one image
to /output/entry.png. The render is fully deterministic: two runs of this
program produce byte-identical files.
"""

import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import make_image

MAX_BYTES = 1024 * 1024
EXPECTED_SIZE = (1024, 1024)


def validate_png(data):
    """Reject anything that is not a well-formed 1024x1024 PNG under 1 MiB."""
    if len(data) > MAX_BYTES:
        raise ValueError("PNG is %d bytes, over the 1 MiB cap" % len(data))
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk")
    w, h = struct.unpack(">II", data[16:24])
    if (w, h) != EXPECTED_SIZE:
        raise ValueError("expected 1024x1024, got %dx%d" % (w, h))
    # Walk every chunk and verify its CRC, so a corrupt file can never be
    # submitted silently.
    pos = 8
    seen_iend = False
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("truncated chunk header")
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            raise ValueError("truncated %s chunk" % tag.decode("latin-1"))
        crc = struct.unpack(">I", data[end - 4:end])[0]
        if zlib.crc32(tag + data[pos + 8:pos + 8 + length]) & 0xffffffff != crc:
            raise ValueError("bad CRC in %s chunk" % tag.decode("latin-1"))
        if tag == b"IEND":
            seen_iend = True
        pos = end
    if not seen_iend:
        raise ValueError("missing IEND chunk")
    return w, h


def main():
    data = make_image.render()
    validate_png(data)
    os.makedirs("/output", exist_ok=True)
    out_path = os.path.join("/output", "entry.png")
    with open(out_path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, 1024x1024)" % (out_path, len(data)))


if __name__ == "__main__":
    main()
