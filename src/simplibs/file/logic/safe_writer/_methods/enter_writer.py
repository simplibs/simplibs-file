from collections.abc import Callable
from pathlib import Path
from typing import IO, Any
from simplibs.path import ensure_parent_dir
# Outers
from ..._commons import create_draft, delete_draft
from ..._validations import raise_destination_exists_error, raise_destination_is_dir_error
# Inners
from ._validations import raise_safe_writer_draft_create_error, raise_safe_writer_draft_open_error


def enter_writer(
    target_path: Path,
    *,
    append: bool,
    exclusive: bool,
    operation: str,
    open_handle: Callable[[Path], IO[Any]],
) -> tuple[Path, IO[Any]]:
    """Check the target, create the draft and open it.

    Args:
        target_path: The normalized target of the writer.
        append: Whether the draft starts with the existing content.
        exclusive: Whether an existing target must not be replaced.
        operation: The word the failure cards use.
        open_handle: Opens the created draft.

    Returns:
        The path of the draft and its open handle.
    """

    # 1. Guarantee the target's folder
    ensure_parent_dir(target_path)

    # 2. A directory at the target can never be replaced by a file
    if target_path.is_dir():
        raise_destination_is_dir_error(target_path, operation)

    # 3. An existing file is only replaced when the caller allows it
    if exclusive and target_path.exists():
        raise_destination_exists_error(target_path, operation)

    # 4. Create the draft — pre-filled with the existing content for append modes
    try:
        draft_path = create_draft(target_path, append=append)
    except OSError as caught_exc:
        raise_safe_writer_draft_create_error(target_path, caught_exc)

    # 5. Open it; a failure removes the draft that was just created
    try:
        handle = open_handle(draft_path)
    except OSError as caught_exc:
        delete_draft(draft_path)
        raise_safe_writer_draft_open_error(target_path, caught_exc)

    # 6. Both belong to the writer from now on
    return draft_path, handle


_DESIGN_NOTES = """
# enter_writer — Everything `with` Does Before the Block

## Purpose
The body of `SafeFileWriter.__enter__`, apart from the question whether the
instance is already active, which belongs to the state of the class.

## Nothing Is Left Behind
A draft that cannot be opened is deleted before the card is raised.
"""
