#!/usr/bin/env python3
"""Copy entry.png located beside this script to the output path.

Usage:
    python3 main.py [output_path]

If output_path is omitted, /output/entry.png is used.
The source image is validated before copying: it must carry the
PNG magic bytes and be no larger than 1 MiB.
"""

import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_SIZE = 1024 * 1024  # 1 MiB
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
DEFAULT_OUTPUT = Path("/output/entry.png")


def main(argv: list[str]) -> int:
    source = Path(__file__).resolve().parent / "entry.png"
    destination = Path(argv[1]) if len(argv) > 1 else DEFAULT_OUTPUT

    try:
        data = source.read_bytes()
    except OSError as exc:
        print(f"error: cannot read {source}: {exc}", file=sys.stderr)
        return 1

    if len(data) > MAX_SIZE:
        print(
            f"error: {source} is {len(data)} bytes, exceeding the 1 MiB limit",
            file=sys.stderr,
        )
        return 1

    if not data.startswith(PNG_MAGIC):
        print(f"error: {source} does not start with PNG magic bytes", file=sys.stderr)
        return 1

    # IHDR width and height are big-endian uint32 values at bytes 16-24.
    if len(data) < 24:
        print(f"error: {source} is too short to contain an IHDR header", file=sys.stderr)
        return 1

    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        print(
            f"error: {source} is {width}x{height}, "
            f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}",
            file=sys.stderr,
        )
        return 1

    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
    except OSError as exc:
        print(f"error: cannot write {destination}: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
