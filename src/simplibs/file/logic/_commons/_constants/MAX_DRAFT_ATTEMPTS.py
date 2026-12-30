from typing import Final


MAX_DRAFT_ATTEMPTS: Final[int] = 100
"""How many random draft names are tried before giving up (a clash is astronomically rare)."""


_DESIGN_NOTES = """
# MAX_DRAFT_ATTEMPTS

## Purpose
How many random draft names are tried before giving up (a clash is astronomically rare).
"""
