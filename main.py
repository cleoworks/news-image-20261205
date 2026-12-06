#!/usr/bin/env python3
"""Entrypoint for the 5 December 2026 news-image entry.

This program is deliberately small: everything it needs ships with the
standard library, and it never touches the network. Its only job is to
hand the finished picture over to the directory the grading kit points
at. The picture itself is rendered beforehand, so at run time this
script just moves one file into place.
"""

import os
import shutil
import sys

# The picture lives next to this script, whatever directory we run from.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(BASE_DIR, "entry.png")


def run():
    # The kit tells us where the picture belongs through the environment;
    # MAKEFUN_OUTPUT_DIR wins, OUTPUT_DIR is the fallback.
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR")
    if not target_dir:
        print("error: MAKEFUN_OUTPUT_DIR (or OUTPUT_DIR) is not set", file=sys.stderr)
        return 1
    os.makedirs(target_dir, exist_ok=True)
    destination = os.path.join(target_dir, "entry.png")
    shutil.copyfile(PICTURE, destination)
    print(f"wrote {destination} ({os.path.getsize(destination)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
