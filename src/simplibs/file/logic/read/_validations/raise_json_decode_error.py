import json
from pathlib import Path
from typing import NoReturn
from simplibs.exception import ConversionError
# Outers
from ....exceptions import SimplibsFileError


def raise_json_decode_error(
    path: Path,
    caught_exc: Exception,
) -> NoReturn:
    """Raise ConversionError when the content of a file cannot be parsed as JSON.

    Args:
        path: The file that was parsed.
        caught_exc: A `json.JSONDecodeError` (with a position), or the
            `ValueError` / `RecursionError` of a value that cannot be converted.
    """

    # 1. Only a syntax error knows where it happened
    if isinstance(caught_exc, json.JSONDecodeError):
        place = f"line {caught_exc.lineno}, column {caught_exc.colno}"
        detail = f"{caught_exc.msg} ({place})."
        hint = f"Check the JSON syntax near {place}."
    else:
        detail = f"{type(caught_exc).__name__}: {caught_exc}"
        hint = "Look for NaN or Infinity, extremely deep nesting or extremely long numbers."

    # 2. Raise structured ConversionError wrapping the original failure
    raise ConversionError(
        error_name="FILE_JSON_DECODE_FAILED",
        label=f"file '{path}'",
        value=str(path),
        problem=(
            f"File '{path}' does not contain valid JSON.",
            detail,
        ),
        expected="A file whose whole content is one valid JSON value.",
        how_to_fix=(
            hint,
            "JSON allows no comments, no trailing commas and only double-quoted strings.",
        ),
        exception=(SimplibsFileError, caught_exc),
    )


_DESIGN_NOTES = """
# raise_json_decode_error — Unparsable JSON

## Purpose
The failure card of `read_json`. The wrapped exception keeps its original type,
so `except json.JSONDecodeError` and `except RecursionError` keep working.
"""
