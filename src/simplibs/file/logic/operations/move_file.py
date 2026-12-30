import os
from pathlib import Path
from simplibs.path import PathLike, ensure_parent_dir, normalize_entry_path
from simplibs.validate import validate_call
# Outers
from ...exceptions import SimplibsFileError
from .._validations import (
    raise_file_access_error,
    raise_file_not_found_error,
    raise_not_a_file_error,
)
from .._commons import replace_with_retry, sync_file, sync_folder
# Inners
from ._validations import raise_file_transfer_error
from ._tools import (
    is_cross_device_error,
    move_across_devices,
    prepare_destination,
)

@validate_call(exception=SimplibsFileError)
def move_file(
    source: PathLike,
    destination: PathLike,
    *,
    overwrite: bool = False,
    sync: bool = False,
) -> Path:
    """Move or rename a file — across folders and across devices.

    Works on the directory ENTRY: a symlink is moved as a link, not as the file
    it points to.

    Args:
        source: The file (or symlink) to move.
        destination: The new FILE path. Its folder is created if missing.
        overwrite: If False (default), an existing destination raises.
        sync: Force the data and the renamed entries to stable storage. A move to
            another device is ALWAYS flushed, because it removes the source.

    Returns:
        The normalized destination `Path`.

    Raises:
        NotFoundError: If the source does not exist.
        StateError: If the source is a directory, or a directory occupies the destination.
        ParamError: If source and destination are the same file.
        AlreadyExistsError: If the destination exists and `overwrite=False`.
        AccessError: If the OS refuses the move.
    """

    # 1. Entry semantics — a symlink in the final position stays a symlink
    source_path = normalize_entry_path(source)
    destination_path = normalize_entry_path(destination)

    # 2. The source must be an existing file entry
    try:
        exists = os.path.lexists(source_path)
        is_file_entry = exists and (source_path.is_symlink() or source_path.is_file())
    except OSError as caught_exc:
        raise_file_access_error(source_path, "move", caught_exc)
    if not exists:
        raise_file_not_found_error(source_path, "move")
    if not is_file_entry:
        raise_not_a_file_error(source_path, "move")

    # 3. Same file? a directory? already there?
    prepare_destination(source_path, destination_path, "move", overwrite=overwrite)

    # 4. Guarantee the destination's folder
    ensure_parent_dir(destination_path)

    # 5. One atomic rename (with `sync`, the data is flushed first)
    try:
        if sync and not source_path.is_symlink():
            sync_file(source_path)
        replace_with_retry(source_path, destination_path)
    except OSError as caught_exc:

        # 5.1 Anything but "different device" is a real failure
        if not is_cross_device_error(caught_exc):
            raise_file_transfer_error(source_path, destination_path, "move", caught_exc)

        # 5.2 Different device — copy completely, then remove the source
        try:
            move_across_devices(source_path, destination_path)
        except OSError as fallback_exc:
            raise_file_transfer_error(source_path, destination_path, "move", fallback_exc)

    # 5.3 A rename is durable once both folders are flushed
    if sync:
        sync_folder(destination_path.parent)
        sync_folder(source_path.parent)

    # 6. The new location
    return destination_path


_DESIGN_NOTES = """
# move_file — Rename and Move, Everywhere

## Purpose
One function for moving and renaming.

## Safeguards
* **Entry semantics.** `normalize_entry_path` keeps a link as the thing moved.
* **Across devices** (`EXDEV`, `WinError 17`) it falls back to an atomic copy
  followed by removing the source (`move_across_devices`).
* **Case-only rename on Windows** (`a.txt` -> `A.txt`) is allowed (see `prepare_destination`).
* **Windows locks** are retried like in `commit_draft` (`replace_with_retry`).
* A directory as the source is a clear card.

## `sync`
The source data is flushed before the rename, both folders after it (Windows
cannot flush a folder; a read-only file is skipped there). Across devices the
copy is ALWAYS flushed before the source is removed, whatever `sync` says.

## `overwrite=False`
A fail-fast check, not a reservation: another process can create the
destination between the check and the rename.
"""
