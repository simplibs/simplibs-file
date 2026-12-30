from pathlib import Path
from typing import IO, Any
# Outers
from ....annotations import EncodingErrors, EncodingName, NewlineMode


def open_draft(
    draft_path: Path,
    *,
    mode: str,
    encoding: EncodingName,
    errors: EncodingErrors,
    newline: NewlineMode,
) -> IO[Any]:
    """Open the draft in the mode the caller of the writer asked for.

    Args:
        draft_path: The draft to open.
        mode: The `WriterMode` of the writer.
        encoding: Text encoding. Ignored in binary modes.
        errors: Handling of unencodable characters. Ignored in binary modes.
        newline: Line ending written for `"\\n"`. Ignored in binary modes.

    Returns:
        The open handle.
    """

    # 1. Append drafts already hold the old content, so "a" continues after it
    open_mode = "a" if "a" in mode else "w"

    # 2. Binary — no encoding, no newline handling
    if "b" in mode:
        return draft_path.open(open_mode + "b")

    # 3. Text — encoding, error handler and line ending as requested
    return draft_path.open(open_mode, encoding=encoding, errors=errors, newline=newline)


_DESIGN_NOTES = """
# open_draft — the Handle the Caller Writes Into

## Purpose
Turns a `WriterMode` into an `open` call on the draft.

## Text Mode and BOM
In text append mode Python's own `TextIOWrapper` knows the draft already has
content and does not write a second BOM for `utf-8-sig`/`utf-16`.
"""
