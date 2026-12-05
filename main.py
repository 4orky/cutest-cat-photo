"""Hand the frozen Mochi portrait to the harness, untouched.
`render.py` already painted the picture with Pillow and froze it as
`entry.png` beside this file: a ginger kitten called Mochi, asleep
nose-to-tail in a sunbeam. This script draws nothing and fetches
nothing. It only vouches for the frozen file and carries it across:
- walk every PNG chunk in order, checking each chunk's CRC, so a
  truncated or tampered file is caught wherever the damage sits;
- demand the picture be exactly 1024 by 1024 and no bigger than a
  mebibyte, with an IHDR first and an empty IEND last;
- copy the bytes verbatim to `/output/entry.png`, or to the folder
  named by `$MAKEFUN_OUTPUT_DIR` when that variable is present;
- read the delivered copy back and compare it with the frozen bytes.
Because the script never looks at the clock, rolls no dice and
touches no network, running it twice yields the same bytes twice,
and any failed check ends the run with a nonzero status instead of
shipping a broken picture."""
from binascii import crc32
from hashlib import sha256
from os import environ
from pathlib import Path
from sys import argv, exit, stderr
OK = 0
BROKEN = 1
PICTURE = "entry.png"
EDGE = 1024
CEILING = 1 << 20
MAGIC = bytes((0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A))
FINISH = bytes((0, 0, 0, 0, 0x49, 0x45, 0x4E, 0x44, 0xAE, 0x42, 0x60, 0x82))
class Flawed(ValueError):
    """Raised when the frozen picture fails any structural check."""
def _iter_chunks(blob):
    """Yield (kind, payload) per chunk, verifying every CRC on the way."""
    if len(blob) > CEILING:
        raise Flawed("picture is %d bytes, above the one-mebibyte ceiling" % len(blob))
    if blob[:len(MAGIC)] != MAGIC:
        raise Flawed("the frozen file does not open with the PNG signature")
    if len(blob) < len(MAGIC) + 25:
        raise Flawed("the frozen file is too short to hold an IHDR chunk")
    offset = len(MAGIC)
    while offset < len(blob):
        if offset + 8 > len(blob):
            raise Flawed("a chunk header is cut off at byte %d" % offset)
        size = int.from_bytes(blob[offset:offset + 4], "big")
        kind = blob[offset + 4:offset + 8]
        start = offset + 8
        stop = start + size
        if stop + 4 > len(blob):
            raise Flawed("the %s chunk overruns the end of the file" % kind.decode("ascii", "replace"))
        payload = blob[start:stop]
        recorded = int.from_bytes(blob[stop:stop + 4], "big")
        if crc32(kind + payload) & 0xFFFFFFFF != recorded:
            raise Flawed("the %s chunk fails its CRC check" % kind.decode("ascii", "replace"))
        if kind == b"IEND" and size != 0:
            raise Flawed("the IEND chunk carries %d stray bytes" % size)
        yield kind, payload
        offset = stop + 4
        if kind == b"IEND":
            if offset != len(blob):
                raise Flawed("bytes trail after the IEND chunk")
            return
    raise Flawed("the file ends without an IEND chunk")
def _check_picture(blob):
    """Return (width, height) once every structural rule holds."""
    chunks = list(_iter_chunks(blob))
    if blob[-len(FINISH):] != FINISH:
        raise Flawed("the file does not close with an empty IEND chunk")
    if not chunks or chunks[0][0] != b"IHDR":
        raise Flawed("the opening chunk is not IHDR")
    header = chunks[0][1]
    if len(header) != 13:
        raise Flawed("the IHDR payload is %d bytes, not 13" % len(header))
    width = int.from_bytes(header[0:4], "big")
    height = int.from_bytes(header[4:8], "big")
    if (width, height) != (EDGE, EDGE):
        raise Flawed("the picture is %d by %d, not %d by %d" % (width, height, EDGE, EDGE))
    if header[8] != 8:
        raise Flawed("the picture uses %d-bit samples, not 8-bit" % header[8])
    if header[9] not in (2, 6):
        raise Flawed("the picture colour type %d is neither RGB nor RGBA" % header[9])
    return (width, height)
def _destination():
    """Return the path the delivered copy must land on."""
    folder = environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(folder) / PICTURE
def _complain(message):
    print("picture rejected: " + message, file=stderr)
    return BROKEN
def run(args):
    """Vouch for the frozen picture, deliver it, prove it arrived."""
    here = Path(__file__).resolve().parent
    frozen = here / PICTURE
    if not frozen.is_file():
        return _complain("no %s sits beside this script" % PICTURE)
    blob = frozen.read_bytes()
    try :
        width, height = _check_picture(blob)
    except Flawed as flaw:
        return _complain(str(flaw))
    target = _destination()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(blob)
    landed = target.read_bytes()
    if blob != landed:
        return _complain("the copy at %s differs from the frozen file" % target)
    print("picture %d by %d, %d bytes, sha256 %s" % (width, height, len(landed), sha256(landed).hexdigest()))
    print("copied verbatim to %s" % target)
    return OK
if __name__ in {"__main__"}:
    exit(run(argv[1:]))
