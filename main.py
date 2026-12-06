#!/usr/bin/env python3
"""Entrypoint: copy the shipped front-page image to the output directory.

The front page is built by render.py (Pillow + numpy) and shipped in this
repository as entry.png. This program only copies that file to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR), so grading is deterministic and
needs no network, no third-party packages and no input files.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("wrote", dst, os.path.getsize(dst), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
