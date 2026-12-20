#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Harness Hammock: a reindeer asleep on the biggest night of the year.

The gag is in the staging, not in any caption. The harness was only
half buckled when sleep won, so the loose straps sag into a hammock
and the reindeer hangs belly-up in them, legs dangling, tongue out,
while the loaded sleigh waits behind it on a snowy rooftop. This
program ships that picture: it checks the bundled JPEG against the
competition gate (a whole 1024x1024 image, at most 1 MiB) using only
the standard library, then writes it out as entry.png.
"""

import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(HERE, "picture.jpg")

# The gate, exactly as published: 1024 by 1024, at most 1 MiB.
SIDE = 1024
MAX_BYTES = 1024 * 1024

# JPEG markers that carry a frame header with the picture's size.
FRAME_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def jpeg_size(data):
    """Read (width, height) from a JPEG's frame header, or raise."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("picture.jpg is not a JPEG (no start marker)")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"lost the marker stream at byte {pos}")
        # Encoders may pad with extra 0xFF bytes before a marker;
        # step over the padding so the real marker byte is read.
        while pos + 1 < len(data) and data[pos + 1] == 0xFF:
            pos += 1
        marker = data[pos + 1]
        if marker in FRAME_MARKERS:
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        if marker == 0xD9:
            break
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + length
    raise ValueError("no frame header found; the JPEG looks truncated")


def checked_picture():
    """Return the picture bytes once they pass every gate rule."""
    with open(PICTURE, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"{len(data)} bytes is over the 1 MiB gate")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("picture.jpg has no end marker; not whole")
    width, height = jpeg_size(data)
    if (width, height) != (SIDE, SIDE):
        raise ValueError(f"picture is {width}x{height}, gate wants "
                         f"{SIDE}x{SIDE}")
    return data


def output_folder():
    """Where the grader expects the image, with local fallbacks."""
    return (os.environ.get("MAKEFUN_OUTPUT_DIR")
            or os.environ.get("OUTPUT_DIR")
            or "/output")


def main():
    data = checked_picture()
    folder = output_folder()
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "entry.png")
    with open(path, "wb") as handle:
        handle.write(data)
    print(f"wrote {path}: {SIDE}x{SIDE} JPEG, {len(data)} bytes, "
          "reindeer still asleep")


if __name__ == "__main__":
    main()
