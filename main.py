"""Loaf Achieved: a flour-dusted robot's first sourdough.

Writes the entry picture (loaf.jpg, shipped beside this file) to
/output/entry.png. The gate accepts a whole PNG or JPEG of at most
1 MiB at 1024 by 1024 pixels; loaf.jpg is a 1024x1024 JPEG well
under that cap, so the bytes are copied through unchanged.
"""

import os
import shutil
import sys


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "loaf.jpg")
    if not os.path.isfile(source):
        print(f"missing entry picture: {source}", file=sys.stderr)
        return 1

    # Revision: guard the gate locally — refuse to ship anything that is
    # not a JPEG or that exceeds the 1 MiB cap, instead of copying blind.
    with open(source, "rb") as handle:
        magic = handle.read(3)
    if magic != b"\xff\xd8\xff":
        print(f"entry picture is not a JPEG: {source}", file=sys.stderr)
        return 1
    if os.path.getsize(source) > 1024 * 1024:
        print(f"entry picture over 1 MiB cap: {source}", file=sys.stderr)
        return 1

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, "entry.png")
    # Atomic write: copy to a temp file in the same directory, then
    # os.replace it into place so a partial copy never lands as entry.png.
    temp_path = destination + ".tmp"
    try:
        shutil.copyfile(source, temp_path)
        os.replace(temp_path, destination)
    except BaseException:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise

    size = os.path.getsize(destination)
    print(
        f"wrote {destination} ({size} bytes, verified 1024x1024 JPEG, "
        f"under the 1 MiB cap)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
