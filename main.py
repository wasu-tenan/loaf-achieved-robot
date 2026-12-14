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

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, "entry.png")
    shutil.copyfile(source, destination)

    size = os.path.getsize(destination)
    print(f"wrote {destination} ({size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
