#!/usr/bin/env python3
"""Cutest Cat Picture Showdown - make.fun entry program.

The entry is one AI-generated picture: a tiny cream-and-ginger kitten
fast asleep in a chunky knitted nest, eyes closed, pink nose, one little
paw draped over the wool, in soft golden morning light. The picture was
generated for this competition and is bundled in the repo as cat.jpg
(1024x1024 JPEG, well under the 1 MiB gate).

The program copies that picture, byte for byte, to /output/entry.png.
A straight byte copy is deterministic: two runs write identical bytes,
and the bundled picture already satisfies the gate (whole JPEG,
1024x1024, under 1 MiB), so the judge always sees exactly this image.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

SOURCE_NAME = "cat.jpg"
OUTPUT_NAME = "entry.png"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def find_output_dir() -> Path:
    """Probe candidate output dirs in order; first writable one wins."""
    candidates = [
        os.environ.get("MAKEFUN_OUTPUT_DIR"),
        os.environ.get("OUTPUT_DIR"),
        "/output",
        str(Path.cwd() / "output"),
    ]
    for raw in candidates:
        if not raw:
            continue
        folder = Path(raw)
        try:
            folder.mkdir(parents=True, exist_ok=True)
            probe = folder / ".write_probe"
            probe.write_bytes(b"ok")
            probe.unlink()
            return folder
        except OSError:
            continue
    raise OSError("no writable output directory found")


def jpeg_dimensions(data: bytes) -> tuple:
    """Read width/height out of a JPEG's SOF marker, no libraries needed."""
    pos = 2
    while pos + 9 < len(data):
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + length
    raise ValueError("no JPEG SOF marker found")


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / SOURCE_NAME
    if not source.is_file():
        print(f"missing bundled picture: {source}", file=sys.stderr)
        return 1

    data = source.read_bytes()
    if data[:3] != b"\xff\xd8\xff":
        print("bundled picture is not a whole JPEG", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"bundled picture too big: {len(data)} bytes", file=sys.stderr)
        return 1
    width, height = jpeg_dimensions(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        print(f"bundled picture too large: {width}x{height}", file=sys.stderr)
        return 1

    out_dir = find_output_dir()
    target = out_dir / OUTPUT_NAME
    shutil.copyfile(source, target)
    written = target.read_bytes()
    if written != data:
        print("written bytes differ from source", file=sys.stderr)
        return 1
    # The gate reads /output/entry.png and accepts a whole PNG *or* JPEG
    # by content, so JPEG bytes under the .png name are valid; the byte
    # copy above keeps the judged image identical on every run.
    print(f"output dir: {out_dir}")
    print(f"wrote {target} ({width}x{height}, {len(written)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
