#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry: ship the frozen picture.

The picture itself was drawn ahead of time by render.py, a procedural
Pillow illustration of a ginger kitten asleep in a sunbeam, and saved next
to this file as entry.png. This program does no drawing at all. Its only
job is to hand that frozen file to the harness, safely:

1. read entry.png from beside this script,
2. check it is a well-formed PNG, 1024x1024, under the 1 MiB cap,
3. write an exact copy to /output/entry.png (or $MAKEFUN_OUTPUT_DIR),
4. read the copy back and confirm it is byte-identical.

Nothing here depends on the clock, on randomness, or on the network, so
two runs produce the same bytes twice. The program exits non-zero if any
check fails, so a broken picture can never be submitted silently.
"""

import hashlib
import os
import struct
import sys
import zlib

IMAGE_NAME = "entry.png"
SIDE = 1024
BYTE_CAP = 1 << 20
SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(reason):
    print("entry failed: " + reason, file=sys.stderr)
    return 1


def png_size(blob):
    """Return (width, height) for a well-formed PNG, else raise ValueError."""
    if len(blob) > BYTE_CAP:
        raise ValueError("image is %d bytes, over the 1 MiB cap" % len(blob))
    if blob[:8] != SIGNATURE:
        raise ValueError("not a PNG file")
    if len(blob) < 33:
        raise ValueError("file too short to hold an IHDR chunk")
    chunk_len, chunk_kind = struct.unpack(">I4s", blob[8:16])
    if chunk_kind != b"IHDR" or chunk_len != 13:
        raise ValueError("first chunk is not a 13-byte IHDR")
    ihdr = blob[16:29]
    stored = struct.unpack(">I", blob[29:33])[0]
    if zlib.crc32(b"IHDR" + ihdr) & 0xFFFFFFFF != stored:
        raise ValueError("IHDR checksum mismatch")
    width, height = struct.unpack(">II", ihdr[:8])
    if (width, height) != (SIDE, SIDE):
        raise ValueError("image is %dx%d, expected %dx%d"
                         % (width, height, SIDE, SIDE))
    if blob[-12:] != b"\x00\x00\x00\x00IEND\xaeB`\x82":
        raise ValueError("file does not end with an empty IEND chunk")
    return width, height


def out_path():
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return folder, os.path.join(folder, IMAGE_NAME)


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, IMAGE_NAME)
    if not os.path.isfile(source):
        return fail("no %s sits beside main.py" % IMAGE_NAME)
    with open(source, "rb") as handle:
        blob = handle.read()
    try:
        width, height = png_size(blob)
    except ValueError as problem:
        return fail(str(problem))
    folder, target = out_path()
    os.makedirs(folder, exist_ok=True)
    with open(target, "wb") as handle:
        handle.write(blob)
    with open(target, "rb") as handle:
        landed = handle.read()
    if landed != blob:
        return fail("the copy in %s differs from %s" % (target, source))
    digest = hashlib.sha256(landed).hexdigest()
    print("image: %dx%d, %d bytes, sha256 %s" % (width, height, len(landed), digest))
    print("delivered unchanged to " + target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
