"""Caught Red-Pawed: The Guilty Dog Christmas Picture Contest.

The picture (entry.png, 1024x1024) shows a chubby golden dog sitting
bolt upright in the host's chair at a ruined Christmas dinner, a white
napkin tucked into its collar and a crooked paper crown sliding down
its head, front paws politely folded like a guest who has been there
all evening. The evidence says otherwise: a picked-clean turkey
skeleton on the platter in front of it, cranberry sauce on its nose,
a gravy drip on its chin, gravy paw prints across the tablecloth,
a toppled wine glass, scattered Brussels sprouts, and a Christmas
pudding with one huge bite missing. Its eyes slide sideways, away
from whoever just walked in.

This program hands that exact image to the grader on every run:
no network, no randomness, no input, nothing regenerated.
"""

import os
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"

# The gate wants a whole PNG (or JPEG), 1024 by 1024, at most 1 MiB.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
EXPECTED_SIZE = (1024, 1024)


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read width and height from the PNG IHDR chunk.

    Layout: 8 magic bytes, then the IHDR chunk — a 4-byte length,
    the letters IHDR, then width and height as big-endian uint32s.
    Checking here means a wrong-sized asset fails loudly on my
    machine instead of quietly at the sealed gate.
    """
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk where one belongs")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def validate(path: Path) -> bytes:
    """Read the artwork and confirm it fits the gate exactly."""
    data = path.read_bytes()
    assert data.startswith(PNG_MAGIC), "entry.png is not a PNG"
    assert len(data) <= MAX_BYTES, (
        f"entry.png is {len(data)} bytes, over the 1 MiB cap"
    )
    size = png_dimensions(data)
    assert size == EXPECTED_SIZE, f"entry.png is {size}, want 1024x1024"
    # Square is the whole point of the gate; a 1024x1023 crop would
    # still look fine to a human and score zero, so say it plainly.
    assert size[0] == size[1], "entry.png must be square"
    # A whole PNG ends with the IEND chunk; a truncated upload would
    # pass the checks above and still fail the gate, so check the tail.
    assert data[-8:-4] == b"IEND", "entry.png is truncated (no IEND chunk)"
    return data


def output_path() -> Path:
    """Where the grader reads the picture.

    In the sandbox that is /output/entry.png; MAKEFUN_OUTPUT_DIR
    stands in for /output when I run the entry locally.
    """
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if override:
        return Path(override) / "entry.png"
    return Path("/output/entry.png")


def main() -> None:
    # The dog denies everything; the program, at least, is honest:
    # it ships exactly the artwork beside it, byte for byte.
    data = validate(SOURCE)
    path = output_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    print(f"wrote {path} ({len(data)} bytes, 1024x1024)")


if __name__ == "__main__":
    main()
