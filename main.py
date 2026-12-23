#!/usr/bin/env python3
"""The cat clearly did not knock over that mug.

Writes the square picture to /output/entry.png (or a path given as argv[1]).
The picture: a chubby orange tabby sitting primly upright beside a freshly
toppled red coffee mug, coffee spilled across the table, a trail of wet
coffee paw prints leading from the spill to its neatly placed paws, and a
wide-eyed stare of total innocence aimed straight at the viewer.
"""

import os
import shutil
import sys

MAX_BYTES = 1024 * 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
JPEG_MAGIC = b"\xff\xd8\xff"
SOURCE_NAME = "entry.png"
DEFAULT_OUTPUT = "/output/entry.png"


def validate_image(path):
    """Gate check: non-empty PNG/JPEG within the 1 MiB cap."""
    size = os.path.getsize(path)
    assert 0 < size <= MAX_BYTES, f"image {size} bytes outside 1..{MAX_BYTES}"
    with open(path, "rb") as handle:
        header = handle.read(len(PNG_MAGIC))
    assert header.startswith((PNG_MAGIC, JPEG_MAGIC)), "image is not PNG or JPEG"
    return size


def deliver(path):
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    source = os.path.join(os.path.dirname(os.path.abspath(__file__)), SOURCE_NAME)
    expected = validate_image(source)
    shutil.copyfile(source, path)
    assert validate_image(path) == expected, "copied image size differs from source"


def run():
    deliver(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUTPUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
