from typing import Final


MAX_NAME_BYTES: Final[int] = 255
"""The longest file name POSIX filesystems accept, counted in bytes."""


_DESIGN_NOTES = """
# MAX_NAME_BYTES

## Purpose
The longest file name POSIX filesystems accept, counted in bytes.
"""
