"""Cutest Cat Picture Showdown entry program.

Copies the entry image (entry.png, shipped in this repository) to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output) and verifies it fits
the competition gate: a whole PNG, at most 1 MiB, 1024 by 1024 pixels.

Python 3.13 standard library only. No network access.
"""

import hashlib
import os
import shutil

MAX_BYTES = 1_048_576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def _png_dimensions(path):
    """Read width and height from a PNG file header (no decoder needed)."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width = int.from_bytes(header[16:20], "big")
    height = int.from_bytes(header[20:24], "big")
    return width, height


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")

    source_hash = _sha256(source)
    size = os.path.getsize(source)
    if size > MAX_BYTES:
        raise ValueError(
            "entry.png is %d bytes, over the 1 MiB gate" % size
        )

    width, height = _png_dimensions(source)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            "entry.png is %dx%d, expected 1024x1024" % (width, height)
        )

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, "entry.png")
    shutil.copyfile(source, destination)

    copied_size = os.path.getsize(destination)
    if copied_size != size:
        raise ValueError("copied entry.png size mismatch")
    copied_hash = _sha256(destination)
    if copied_hash != source_hash:
        raise ValueError("copied entry.png sha256 mismatch")
    print(
        "wrote %s (%d bytes, %dx%d, sha256 %s)"
        % (destination, size, width, height, source_hash)
    )


if __name__ == "__main__":
    main()
