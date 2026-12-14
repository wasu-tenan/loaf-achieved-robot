#!/usr/bin/env python3
"""Deliver the flour-dusted robot picture to the grader.

``loaf.jpg`` -- a 1024x1024 JPEG -- sits next to this script. Running
the script validates that picture and installs an unchanged copy as
``entry.png`` inside ``$MAKEFUN_OUTPUT_DIR`` (``/output`` when the
variable is unset or empty).

Validation is deliberately strict, so a damaged or swapped picture
fails loudly here instead of scoring zero downstream:

* the file must exist and be readable;
* it must be non-empty and no larger than 1 MiB;
* it must open with the JPEG Start Of Image marker (FF D8 FF); and
* it must close with the End Of Image marker (FF D9), which catches
  a truncated download that still has a plausible header.

Installation is atomic: bytes go to a temporary file in the target
directory, are flushed to disk, and are then renamed over
``entry.png`` with ``os.replace``. The output directory itself is
only ever created (``exist_ok=True``), never removed -- it is the
grader's mount point, not ours to delete.
"""

import os
import sys

# JPEG framing markers: a stream opens FF D8 (Start Of Image) with
# the next marker beginning FF, and closes FF D9 (End Of Image).
JPEG_OPENING = b"\xff\xd8\xff"
JPEG_CLOSING = b"\xff\xd9"

ONE_MEBIBYTE = 1024 * 1024

SOURCE_FILENAME = "loaf.jpg"
ENTRY_FILENAME = "entry.png"
TEMP_SUFFIX = ".part"


class EntryProblem(Exception):
    """A user-facing failure: message is printed, exit code is 1."""


def source_picture_path():
    """Absolute path of the picture shipped beside this script."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(script_dir, SOURCE_FILENAME)


def destination_entry_path():
    """Where the grader will look, honouring MAKEFUN_OUTPUT_DIR."""
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return output_dir, os.path.join(output_dir, ENTRY_FILENAME)


def read_picture(path):
    """Return the picture bytes, or raise EntryProblem with a reason."""
    try:
        with open(path, "rb") as stream:
            return stream.read()
    except FileNotFoundError:
        raise EntryProblem(
            f"entry picture is missing: expected {path} beside main.py"
        ) from None
    except IsADirectoryError:
        raise EntryProblem(
            f"entry picture path is a directory, not a file: {path}"
        ) from None
    except PermissionError:
        raise EntryProblem(
            f"entry picture exists but is not readable: {path}"
        ) from None
    except OSError as exc:
        raise EntryProblem(
            f"could not read entry picture {path}: {exc.strerror or exc}"
        ) from None


def check_picture(data, path):
    """Reject empty, oversized, non-JPEG, or truncated picture bytes."""
    size = len(data)
    if size == 0:
        raise EntryProblem(f"entry picture is empty (0 bytes): {path}")
    if size > ONE_MEBIBYTE:
        raise EntryProblem(
            f"entry picture is {size} bytes, exceeding the "
            f"{ONE_MEBIBYTE}-byte (1 MiB) limit: {path}"
        )
    if not data.startswith(JPEG_OPENING):
        opening = " ".join(f"{byte:02x}" for byte in data[:3])
        raise EntryProblem(
            f"entry picture is not a JPEG: it starts with [{opening}] "
            f"instead of the JPEG marker [ff d8 ff]: {path}"
        )
    if not data.endswith(JPEG_CLOSING):
        closing = " ".join(f"{byte:02x}" for byte in data[-2:])
        raise EntryProblem(
            f"entry picture looks truncated: it ends with [{closing}] "
            f"instead of the JPEG end-of-image marker [ff d9]: {path}"
        )


def install_entry(data, output_dir, entry_path):
    """Atomically place ``data`` at ``entry_path``.

    Creates ``output_dir`` if needed and never deletes it. On any
    failure the temporary file is cleaned up and EntryProblem is
    raised, leaving a previous entry (if any) untouched.
    """
    try:
        os.makedirs(output_dir, exist_ok=True)
    except OSError as exc:
        raise EntryProblem(
            f"could not create output directory {output_dir}: "
            f"{exc.strerror or exc}"
        ) from None

    temp_path = entry_path + TEMP_SUFFIX
    try:
        with open(temp_path, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_path, entry_path)
    except OSError as exc:
        try:
            os.unlink(temp_path)
        except OSError:
            pass  # Nothing to clean up; the real error is below.
        raise EntryProblem(
            f"could not write entry to {entry_path}: "
            f"{exc.strerror or exc}"
        ) from None


def run():
    picture_path = source_picture_path()
    output_dir, entry_path = destination_entry_path()

    data = read_picture(picture_path)
    check_picture(data, picture_path)
    install_entry(data, output_dir, entry_path)

    print(
        f"entry ready: {entry_path} "
        f"({len(data)} bytes, JPEG verified, within the 1 MiB limit)"
    )
    return 0


def main():
    try:
        return run()
    except EntryProblem as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
