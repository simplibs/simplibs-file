import shutil
from pathlib import Path
# Outers
from ..._commons import commit_draft, create_draft, delete_draft


def copy_atomically(
    source: Path,
    destination: Path,
    *,
    overwrite: bool = True,
    sync: bool = False,
) -> None:
    """Copy a file so that `destination` is either the complete copy or untouched.

    Args:
        source: An existing regular file.
        destination: The target path; its folder must already exist.
        overwrite: If False, an existing destination is never replaced.
        sync: If True, force the copy to stable storage before it becomes visible.
    """

    # 1. A private draft next to the destination — the same place a SafeFileWriter would use
    draft_path = create_draft(destination, append=False, private=True)

    # 2. Copy the data and the metadata (permissions, times) into it, then swap it in
    try:
        shutil.copyfile(source, draft_path)
        commit_draft(draft_path, destination, stat_from=source, exclusive=not overwrite, sync=sync)

    # 3. Whatever went wrong, the draft goes away and the error continues
    except BaseException:
        delete_draft(draft_path)
        raise


_DESIGN_NOTES = """
# copy_atomically — a Copy That Cannot Be Half-Done

## Purpose
`shutil.copy2` writes straight into the destination: an interruption leaves a
truncated file that looks complete. For a BACKUP that is the worst possible
failure. Here the copy goes into a draft and is swapped in at the end — the
same mechanism as `SafeFileWriter`, reusing its three draft helpers.

## Metadata
`copyfile` + `copystat` is what `copy2` does: permissions and times of the
source. `commit_draft(stat_from=...)` applies them after the data was flushed,
instead of the mode of a destination being replaced.

## Used By
`copy_file`, `backup_file`, and the cross-device fallback of `move_file`.
"""
