"""The World Today — 4 December 2026 in one image.

Copies the front-page image shipped in this repository to the output
path make.fun grades: $MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png).

Standard library only, deterministic, no network. The output is a
byte-for-byte copy of entry.jpg, so every run writes identical bytes.
"""

import hashlib
import os
import struct
import sys

SOURCE_NAME = "entry.jpg"
OUTPUT_NAME = "entry.png"


def jpeg_dimensions(data: bytes) -> tuple:
    """Return (width, height) parsed from a JPEG header, or (0, 0)."""
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = struct.unpack(">H", data[i + 5:i + 7])[0]
            width = struct.unpack(">H", data[i + 7:i + 9])[0]
            return (width, height)
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        i += 2 + length
    return (0, 0)


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, OUTPUT_NAME)

    with open(source, "rb") as src:
        data = src.read()

    digest = hashlib.sha256(data).hexdigest()

    with open(target, "wb") as dst:
        dst.write(data)

    # The grader must be able to read the file: make it world-readable.
    # (A file staged via mkstemp keeps mode 0600 and is unreadable.)
    os.chmod(target, 0o644)

    # Post-delivery verification: read the delivered file back and
    # confirm it is byte-identical to the source, within the size cap,
    # and at most 1024x1024 pixels before reporting success.
    with open(target, "rb") as delivered:
        delivered_data = delivered.read()
    delivered_digest = hashlib.sha256(delivered_data).hexdigest()
    if delivered_digest != digest:
        print("ERROR: delivered file differs from source", file=sys.stderr)
        return 1
    if len(delivered_data) > 1048576:
        print("ERROR: delivered file exceeds 1 MiB", file=sys.stderr)
        return 1
    width, height = jpeg_dimensions(delivered_data)
    if width > 1024 or height > 1024:
        print("ERROR: delivered image exceeds 1024x1024", file=sys.stderr)
        return 1

    print("wrote %s (%d bytes, sha256 %s, %dx%d, verified)"
          % (target, len(data), digest, width, height))
    return 0


if __name__ == "__main__":
    sys.exit(main())
