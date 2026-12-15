#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot's first sourdough.

The picture: a tiny kitchen robot in a too-big floppy chef hat and a
checkered apron, face and apron dusted white after losing a fight with
a tipped-over flour sack (it even grew a flour moustache), one glowing
teal eye squinting shut with pride while the other beams, both arms
hoisting a board whose hilariously lopsided sourdough sags and droops
over the edge like it might slide off. Warm kitchen behind, kept
uncluttered so the hopeful face and the sagging loaf carry the joke.

This program writes that picture (entry.jpg, shipped beside this file)
to /output/entry.png. The contest gate accepts a whole PNG or JPEG of
at most 1 MiB and 1024x1024 pixels, so the JPEG bytes go out as they
are, after a stdlib-only check that the file really is a complete JPEG
within those caps. Set OUTPUT_DIR to redirect the output locally.
"""

import os
import sys

MAX_BYTES = 1024 * 1024
MAX_EDGE = 1024

# JPEG markers that carry a start-of-frame segment with the dimensions.
SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
               0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def jpeg_dimensions(data):
    """Return (width, height) parsed from a JPEG byte string, or None."""
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        return None
    if data[-2] != 0xFF or data[-1] != 0xD9:  # must end with EOI: whole file
        return None
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            return None
        marker = data[pos + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2  # standalone markers have no segment body
            continue
        seg_len = (data[pos + 2] << 8) | data[pos + 3]
        if seg_len < 2 or pos + 2 + seg_len > len(data):
            return None
        if marker in SOF_MARKERS:
            if seg_len < 7:
                return None
            height = (data[pos + 5] << 8) | data[pos + 6]
            width = (data[pos + 7] << 8) | data[pos + 8]
            return width, height
        if marker == 0xDA:  # start of scan: dimensions should have appeared
            return None
        pos += 2 + seg_len
    return None


def check_picture(data):
    """Raise ValueError unless data is a whole JPEG inside the caps."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture is {len(data)} bytes, over the 1 MiB cap")
    dims = jpeg_dimensions(data)
    if dims is None:
        raise ValueError("picture is not a complete JPEG")
    width, height = dims
    if width > MAX_EDGE or height > MAX_EDGE:
        raise ValueError(f"picture is {width}x{height}, over the 1024x1024 cap")
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.jpg")
    try:
        with open(src, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        print(f"cannot read entry picture {src}: {exc}", file=sys.stderr)
        return 1
    try:
        width, height = check_picture(data)
    except ValueError as exc:
        print(f"entry picture rejected: {exc}", file=sys.stderr)
        return 1
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(dst, "wb") as fh:
        fh.write(data)
    print(f"wrote {dst}: JPEG {width}x{height}, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
