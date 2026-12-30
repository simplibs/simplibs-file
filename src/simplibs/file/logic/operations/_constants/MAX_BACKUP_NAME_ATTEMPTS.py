from typing import Final


MAX_BACKUP_NAME_ATTEMPTS: Final[int] = 100
"""How many times another name is looked for when a backup name is taken mid-way."""


_DESIGN_NOTES = """
# MAX_BACKUP_NAME_ATTEMPTS

## Purpose
How many times another name is looked for when a backup name is taken mid-way.
"""
