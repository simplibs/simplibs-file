import os
from pathlib import Path


def sync_folder(folder: Path) -> None:
    """Persist the entries of a folder (a rename, a removal) — best effort.

    Args:
        folder: The folder to flush. Does nothing on Windows, which cannot do it.
    """

    # 1. Windows cannot open a folder for flushing
    if os.name == "nt":
        return

    # 2. Some filesystems refuse; the operation itself has already succeeded
    try:
        descriptor = os.open(folder, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    except OSError:
        pass


_DESIGN_NOTES = """
# sync_folder — Make a Rename Durable

## Purpose
A rename or a removal lives in the folder, not in the file. Shared by
`commit_draft`, `move_file` and `move_across_devices`.
"""
