#!/usr/bin/env python3
"""Loaf Achieved: A Flour-Dusted Robot's First Sourdough.

Writes one image to /output/entry.png. The picture ships in this
repository as assets/entry.jpg: a tiny earnest kitchen robot, apron and
face dusted white with flour, one glowing amber eye wide and the other
squinting with pride, both arms hoisting a board whose hilariously
lopsided sourdough loaf sags and leans like it might slide off.

The gate accepts a whole PNG or JPEG of at most 1 MiB and 1024x1024
pixels at /output/entry.png. The shipped asset is a whole JPEG at
exactly 1024x1024 and well under 1 MiB, so the program validates its
magic bytes and size, then copies it unchanged. Copying fixed bytes
makes every run deterministic. Standard library only, no network.
"""

import os
import sys

MAX_BYTES = 1024 * 1024  # 1 MiB gate limit
OUTPUT_PATH = "/output/entry.png"
JPEG_MAGIC = b"\xff\xd8\xff"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def asset_candidates():
    """Places the shipped picture may sit, most specific first.

    The grader runs `python3 -P -s /bot/main.py`, so the asset is
    resolved relative to this file, never assumed from the working
    directory. The cwd fallbacks only help local runs.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    yield os.path.join(here, "assets", "entry.jpg")
    yield os.path.join(os.getcwd(), "assets", "entry.jpg")
    yield os.path.join(here, "entry.jpg")


def read_entry_image():
    for path in asset_candidates():
        if os.path.isfile(path):
            with open(path, "rb") as handle:
                return path, handle.read()
    raise FileNotFoundError("assets/entry.jpg not found beside main.py")


def validate(data):
    if not data:
        raise ValueError("entry image is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(
            "entry image is %d bytes, over the 1 MiB gate limit" % len(data)
        )
    if data.startswith(JPEG_MAGIC):
        if not data.endswith(b"\xff\xd9"):
            raise ValueError("JPEG is truncated: missing end-of-image marker")
    elif data.startswith(PNG_MAGIC):
        if b"IEND" not in data[-16:]:
            raise ValueError("PNG is truncated: missing IEND chunk")
    else:
        raise ValueError("entry image is neither a whole JPEG nor a whole PNG")


def main():
    source, data = read_entry_image()
    validate(data)
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    # Write via a temp file in the same directory, then rename, so a
    # reader never sees a half-written entry.png.
    tmp_path = OUTPUT_PATH + ".tmp"
    with open(tmp_path, "wb") as handle:
        handle.write(data)
    os.replace(tmp_path, OUTPUT_PATH)
    print(
        "wrote %s (%d bytes) from %s" % (OUTPUT_PATH, len(data), source)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
