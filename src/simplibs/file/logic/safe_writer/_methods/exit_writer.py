from pathlib import Path
from typing import IO, Any
# Outers
from ..._commons import commit_draft, delete_draft
from ..._validations import raise_destination_exists_error, raise_file_access_error
# Inners
from ._validations import raise_safe_writer_commit_error


def exit_writer(
    handle: IO[Any],
    draft_path: Path,
    target_path: Path,
    *,
    failed: bool,
    exclusive: bool,
    sync: bool,
    operation: str,
) -> None:
    """Close the handle, then commit the draft or discard it.

    Args:
        handle: The open handle of the draft.
        draft_path: The draft.
        target_path: The file the draft should become.
        failed: Whether the `with` block ended with an exception.
        exclusive: Whether an existing target must not be replaced.
        sync: Force the finished file to stable storage.
        operation: The word the failure cards use.
    """

    # 1. Close first; remember a failure (a full disk shows up here) instead of raising it
    close_error: OSError | None = None
    try:
        handle.close()
    except OSError as caught_exc:
        close_error = caught_exc

    # 2. An exception from the block wins — discard the draft, keep the original
    if failed:
        delete_draft(draft_path)
        return

    # 3. The data never fully reached the draft — discard it and say so
    if close_error is not None:
        delete_draft(draft_path)
        raise_file_access_error(target_path, operation, close_error)

    # 4. Swap the draft in; a failed swap leaves the original untouched
    try:
        commit_draft(draft_path, target_path, exclusive=exclusive, sync=sync)
    except OSError as caught_exc:
        delete_draft(draft_path)
        if isinstance(caught_exc, FileExistsError) and exclusive:
            raise_destination_exists_error(target_path, operation)
        raise_safe_writer_commit_error(target_path, caught_exc)


_DESIGN_NOTES = """
# exit_writer — Commit or Discard

## Purpose
The body of `SafeFileWriter.__exit__` once there is a draft to finish.

## Close Before Anything Else
A failed close (full disk) must not fly out before the draft is deleted, and
must not hide an exception of the block. It is remembered and reported only
when the block itself succeeded.
"""
