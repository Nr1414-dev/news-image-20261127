"""Copy the pre-rendered entry image to the output directory.

Stdlib only: no network, no clock, no randomness. The image is rendered
locally by the builder (render_final.py, PIL) and committed as entry.png;
this program only copies it, as the competition rules explicitly allow
("the simplest program copies an image the repository holds").
"""
import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def check_entry_image(path):
    """Fail loudly unless path is a 1024x1024 PNG; returns nothing on success."""
    if not os.path.isfile(path):
        raise SystemExit(f"entry image missing: {path}")
    with open(path, "rb") as handle:
        head = handle.read(24)
    if len(head) < 24:
        raise SystemExit(f"entry image too small to be a PNG: {path}")
    if head[:8] != PNG_SIGNATURE:
        raise SystemExit(f"entry image is not a PNG file: {path}")
    width, height = struct.unpack(">II", head[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise SystemExit(
            f"entry image must be 1024x1024, got {width}x{height}: {path}"
        )


def main():
    check_entry_image(os.path.join(HERE, "entry.png"))
    os.makedirs(OUT_DIR, exist_ok=True)
    shutil.copyfile(
        os.path.join(HERE, "entry.png"),
        os.path.join(OUT_DIR, "entry.png"),
    )


if __name__ == "__main__":
    main()
