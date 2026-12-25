#!/usr/bin/env python3
"""Deliver the proud-cat artwork for the wordless picture contest.

The picture itself ships next to this script as artwork.png. Running the
script simply places a byte-for-byte copy at /output/entry.png, which is
where the contest harness looks for the finished entry. Nothing here needs
the network or any third-party package.
"""

import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "artwork.png"
DESTINATION = Path("/output/entry.png")

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1024 * 1024


def check_artwork(path: Path) -> str | None:
    """Return a problem description, or None when the artwork is fit to ship."""
    data = path.read_bytes()
    if len(data) > MAX_BYTES:
        return f"artwork is {len(data)} bytes, over the 1 MiB limit"
    if not data.startswith(PNG_SIGNATURE):
        return "artwork is not a PNG file"
    # A real PNG opens with an IHDR chunk right after the signature; a
    # shorter file is truncated, so say that plainly instead of crashing
    # while trying to read dimensions that are not there.
    if len(data) < 24 or data[12:16] != b"IHDR":
        return "artwork PNG is truncated or missing its IHDR header"
    # The IHDR chunk follows the signature: length, type, then width/height.
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != EXPECTED_SIZE:
        return f"artwork is {width}x{height}, expected 1024x1024"
    return None


def main() -> int:
    if not SOURCE.is_file():
        print(f"missing artwork: {SOURCE}", file=sys.stderr)
        return 1

    problem = check_artwork(SOURCE)
    if problem is not None:
        print(problem, file=sys.stderr)
        return 1

    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, DESTINATION)
    print(f"wrote {DESTINATION} ({DESTINATION.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
