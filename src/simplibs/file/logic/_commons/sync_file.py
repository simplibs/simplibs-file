import os
from pathlib import Path


def sync_file(path: Path) -> None:
    """Force the data of an existing file to stable storage.

    Args:
        path: A regular file.
    """

    # 1. Windows flushes only through a writable handle
    flags = os.O_RDWR if os.name == "nt" else os.O_RDONLY
    try:
        descriptor = os.open(path, flags)
    except PermissionError:
        if os.name != "nt":
            raise
        return

    # 2. Flush and close
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


_DESIGN_NOTES = """
# sync_file — Flush a File That Is Only Being Renamed

## Purpose
Used by `move_file(sync=True)`: a rename writes no data, so what is still in the
system cache has to be flushed separately.
"""
