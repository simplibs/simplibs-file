from pathlib import Path
from typing import NoReturn
from simplibs.exception import StateError
# Outers
from ....exceptions import SimplibsFileError


def raise_safe_writer_already_active_error(
    target_path: Path,
) -> NoReturn:
    """Raise StateError when an active `SafeFileWriter` is entered again.

    Args:
        target_path: The target of the writer.
    """

    # 1. Raise structured StateError
    raise StateError(
        error_name="SAFE_WRITER_ALREADY_ACTIVE",
        label=f"writer for '{target_path}'",
        value=str(target_path),
        problem=f"This writer for '{target_path}' is already inside a `with` block.",
        expected="A writer instance that is not currently in use.",
        how_to_fix="Use the handle of the outer block, or create a second SafeFileWriter.",
        exception=(SimplibsFileError, RuntimeError),
    )


_DESIGN_NOTES = """
# raise_safe_writer_already_active_error — No Nested Entry

## Purpose
The failure card of `SafeFileWriter.__enter__` on an active instance.
"""
