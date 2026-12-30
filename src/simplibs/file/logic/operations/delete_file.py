import os
import stat
from pathlib import Path
from simplibs.path import PathLike, normalize_entry_path
from simplibs.validate import validate_call
# Outers
from ...exceptions import SimplibsFileError
from .._validations import (
    raise_file_access_error,
    raise_file_not_found_error,
    raise_not_a_file_error,
)


@validate_call(exception=SimplibsFileError)
def delete_file(
    path: PathLike,
    *,
    missing_ok: bool = False,
    force: bool = False,
) -> Path:
    """Delete a file — or a symlink, without touching what it points to.

    Args:
        path: The file or symlink to delete.
        missing_ok: If True, a missing path is accepted silently.
        force: If True, a read-only file is made writable first (a problem
            on Windows, where read-only files cannot be deleted).

    Returns:
        The normalized path of the (now deleted) entry.

    Raises:
        NotFoundError: If nothing exists there and `missing_ok=False`.
        StateError: If the path is a directory.
        AccessError: If the OS refuses the deletion.
    """

    # 1. Entry semantics — "link" means the link itself
    entry = normalize_entry_path(path)

    # 2. Ask the disk about the ENTRY (a dangling symlink exists as an entry)
    try:
        exists = os.path.lexists(entry)
        is_file_entry = exists and (entry.is_symlink() or entry.is_file())
    except OSError as caught_exc:
        raise_file_access_error(entry, "delete", caught_exc)

    # 3. Missing
    if not exists:
        if missing_ok:
            return entry
        raise_file_not_found_error(entry, "delete")

    # 4. A directory (or a special entry) is not something this function deletes
    if not is_file_entry:
        raise_not_a_file_error(entry, "delete")

    # 5. Delete
    try:
        entry.unlink()

    # 5.1 It vanished since the check
    except FileNotFoundError:
        if not missing_ok:
            raise_file_not_found_error(entry, "delete")

    # 5.2 Read-only (Windows) — with `force` clear the flag and try once more
    except PermissionError as caught_exc:
        # Only Windows refuses to delete because of the file's own flag; elsewhere the
        # refusal comes from the folder, and changing the file's mode would only damage it
        if not force or os.name != "nt" or entry.is_symlink():
            raise_file_access_error(entry, "delete", caught_exc)
        original_mode = None
        try:
            original_mode = stat.S_IMODE(entry.stat().st_mode)
            os.chmod(entry, stat.S_IWRITE)
            entry.unlink()
        except OSError as retry_exc:

            # A failed deletion leaves the file as it was
            if original_mode is not None:
                try:
                    os.chmod(entry, original_mode)
                except OSError:
                    pass
            raise_file_access_error(entry, "delete", retry_exc)

    # 5.3 Any other OS refusal
    except OSError as caught_exc:
        raise_file_access_error(entry, "delete", caught_exc)

    # 6. The deleted entry's path
    return entry


_DESIGN_NOTES = """
# delete_file — Delete the Entry, Not Its Target

## Purpose
Removes one file or one link.

## Entry Semantics
`normalize_path` follows symlinks and would delete the file a link points to.
`normalize_entry_path` resolves only the folder, so the link itself is removed,
a dangling one too.

## Type Check and `force`
* A directory raises a clear `StateError`.
* `force=True` clears the read-only flag, because on Windows a read-only file
  cannot be deleted. Off by default: removing a protection is an explicit choice.
  The flag of a symlink's TARGET is never touched.

## Race
A file removed by someone else between the check and `unlink` is the same
outcome the caller wanted with `missing_ok=True`, and an honest "not found"
otherwise.

## `force` Is for Windows Only
Only there does a file's read-only flag block its deletion. Elsewhere the
refusal comes from the folder, and a `chmod` would leave the file damaged. If
the retry fails, the original mode is put back.
"""
