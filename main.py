#!/usr/bin/env python3
"""Emit the cat-mug entry image byte-identically.

Writes the sibling ``entry.png`` (1024x1024) to, in priority order:
  1. ``argv[1]`` if given,
  2. ``$MAKEFUN_OUTPUT_DIR/entry.png`` if that env var is set,
  3. ``/output/entry.png`` otherwise.
The PNG signature and IHDR dimensions are validated before copying.
"""

import os
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
SOURCE = Path(__file__).resolve().parent / "entry.png"


def resolve_destination(argv: list[str]) -> Path:
    """argv[1] wins, then $MAKEFUN_OUTPUT_DIR/entry.png, else /output/entry.png."""
    if len(argv) > 1:
        return Path(argv[1])
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if output_dir:
        return Path(output_dir) / "entry.png"
    return Path("/output") / "entry.png"


def validate_png(data: bytes, source: Path) -> None:
    """Require a PNG signature and a 1024x1024 IHDR before any output."""
    if len(data) < 24 or data[:8] != PNG_SIGNATURE:
        raise SystemExit(f"{source}: not a PNG (bad signature)")
    if data[12:16] != b"IHDR":
        raise SystemExit(f"{source}: missing IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise SystemExit(
            f"{source}: expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}, "
            f"got {width}x{height}"
        )


def emit(source: Path, destination: Path) -> None:
    """Copy source to destination byte-identically after validation."""
    data = source.read_bytes()
    validate_png(data, source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)


def main(argv: list[str]) -> int:
    emit(SOURCE, resolve_destination(argv))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
