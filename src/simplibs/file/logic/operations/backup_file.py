from pathlib import Path
from simplibs.path import PathLike, make_unique_path
from simplibs.path.shared_api import is_valid_suffix
from simplibs.validate import validate_call
# Outers
from ...exceptions import SimplibsFileError
from .._commons import resolve_source_file
# Inners
from ._tools import build_timestamp, copy_atomically
from ._validations import (
    raise_file_transfer_error,
    raise_invalid_suffix_error,
    raise_same_file_error,
)
from ._constants import MAX_BACKUP_NAME_ATTEMPTS


@validate_call(exception=SimplibsFileError)
def backup_file(
    path: PathLike,
    *,
    suffix: str = ".bak",
    timestamp: bool = True,
    sync: bool = False,
) -> Path:
    """Create a backup copy of a file next to it, never overwriting an older backup.

    The copy is atomic: a backup is either complete or does not exist.

    Args:
        path: The file to back up.
        suffix: Appended to the backup's name. Defaults to `".bak"`; `""` is allowed.
        timestamp: If True (default), a `YYYYMMDD_HHMMSS` stamp is inserted
            before the extension.
        sync: Force the backup to stable storage.

    Returns:
        The normalized path of the new backup, e.g. `report_20261013_142530.txt.bak`.

    Raises:
        ParamError: If `suffix` is malformed, or the backup name would equal the source.
        NotFoundError, StateError: If the source is missing or not a file.
        OperationError: If no free numbered name can be found.
        AccessError: If the OS refuses the copy.
    """

    # 1. A malformed suffix would produce names like "report.txtbak"
    if not is_valid_suffix(suffix):
        raise_invalid_suffix_error(suffix, "backup")

    # 2. A verified source
    source = resolve_source_file(path, "backup")

    # 3. Build the backup's name: <stem>[_<timestamp>]<extension><suffix>
    name_parts = [source.stem]
    if timestamp:
        name_parts.append(build_timestamp())
    candidate = source.with_name("_".join(name_parts) + source.suffix + suffix)

    # 4. Without a stamp and a suffix the "backup" would be the source itself
    if candidate == source:
        raise_same_file_error(source, "backup")

    # 5. Publish exclusively under the first free name; a name taken in the meantime moves on to the next
    attempt = 0
    while True:
        attempt += 1
        backup_path = make_unique_path(candidate)
        try:
            copy_atomically(source, backup_path, overwrite=False, sync=sync)
        except OSError as caught_exc:
            if isinstance(caught_exc, FileExistsError) and attempt < MAX_BACKUP_NAME_ATTEMPTS:
                continue
            raise_file_transfer_error(source, backup_path, "backup", caught_exc)

        # 6. The finished backup
        return backup_path


_DESIGN_NOTES = """
# backup_file — a Backup That Cannot Be Half-Made or Overwritten

## Purpose
A copy next to the file that is complete or does not exist.

## Safeguards
* **No silent overwrite.** The stamp has a one-second resolution;
  `make_unique_path` turns a second backup in that second into `... (1)`.
* **Atomic.** A truncated `.bak` that looks like a real backup is the worst
  failure a backup can have.
* **Suffix validated** (`is_valid_suffix`), and `timestamp=False` with
  `suffix=""` (a "backup" equal to the source) is a `ParamError`.
* **Testable clock** via `build_timestamp`.
* A directory as the source is a card, not a raw `OSError`.

## Name Shape
`<stem>[_<timestamp>]<extension><suffix>`.

## Where the Backup Lives
Next to the REAL file: the source is normalized with symlinks resolved.

## Race
`make_unique_path` only looks, so the copy is published exclusively; a name
taken in the meantime leads to the next free one.
"""
