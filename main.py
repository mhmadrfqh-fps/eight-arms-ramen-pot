#!/usr/bin/env python3
"""Eight Arms, One Ramen Pot — make.fun entry program.

The artwork shows a cheerful teal octopus ramen chef in a cozy,
lantern-lit kitchen. With eight arms it multitasks around a single
steaming ramen pot: lifting noodles with chopsticks, ladling broth,
sprinkling chopped scallions, placing a halved egg, tossing a pan,
wiping sweat with a towel, and ringing the service bell — all at once.

AI-generated imagery is allowed for this bounty, so the finished
1024x1024 PNG is bundled in this repository under assets/entry.png.
This program simply copies that asset to /output/entry.png, which is
the path the grader expects. An ENTRY_OUTPUT environment variable can
override the destination for local testing only; the default is
always /output/entry.png.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024  # 1 MiB grader limit


def validate_png(path: Path) -> tuple[int, int, int]:
    """Validate PNG signature, IHDR dimensions, and file size.

    Returns (width, height, size_bytes). Raises ValueError with a
    human-readable message when the asset does not meet the spec:
    a real PNG, exactly 1024x1024, and at most 1 MiB.
    """
    data = path.read_bytes()
    size = len(data)
    if size > MAX_BYTES:
        raise ValueError(f"asset is {size} bytes, over the 1 MiB limit")
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        raise ValueError("asset does not start with the PNG signature")
    # IHDR is the first chunk: 4-byte length, b"IHDR", then width/height
    # as big-endian uint32 at byte offsets 16 and 20.
    if data[12:16] != b"IHDR":
        raise ValueError("asset is missing the IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"asset is {width}x{height}, expected "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    return width, height, size


def asset_path() -> Path:
    """Return the bundled artwork path, resolved from this file."""
    here = Path(__file__).resolve().parent
    return here / "assets" / "entry.png"


def output_path() -> Path:
    """Return the destination path (default /output/entry.png)."""
    override = os.environ.get("ENTRY_OUTPUT")
    if override:
        return Path(override)
    return Path("/output/entry.png")


def main() -> int:
    source = asset_path()
    destination = output_path()

    if not source.is_file():
        print(f"error: bundled artwork not found: {source}", file=sys.stderr)
        return 1

    try:
        width, height, size = validate_png(source)
    except ValueError as exc:
        print(f"error: invalid artwork: {exc}", file=sys.stderr)
        return 1
    print(f"validated {source.name}: PNG {width}x{height}, {size} bytes")

    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)
    print(f"wrote {destination} ({destination.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
