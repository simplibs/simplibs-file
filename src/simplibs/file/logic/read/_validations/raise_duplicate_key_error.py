from pathlib import Path
from typing import NoReturn
from simplibs.exception import ConversionError
# Outers
from ....exceptions import SimplibsFileError


def raise_duplicate_key_error(
    path: Path,
    key: str,
) -> NoReturn:
    """Raise ConversionError when an object in a JSON file repeats a key.

    Args:
        path: The file that was parsed.
        key: The repeated key.
    """

    # 1. Raise structured ConversionError, also catchable as ValueError
    raise ConversionError(
        error_name="FILE_JSON_DUPLICATE_KEY",
        label=f"file '{path}'",
        value=str(path),
        problem=(
            f"File '{path}' contains a JSON object with a repeated key.",
            f"Repeated key: {key!r}.",
        ),
        expected="Every key of one JSON object written only once.",
        how_to_fix=(
            "Remove or rename the repeated key in the file.",
            "Pass reject_duplicate_keys=False to let the last value win.",
        ),
        exception=(SimplibsFileError, ValueError),
    )


_DESIGN_NOTES = """
# raise_duplicate_key_error — Repeated JSON Key

## Purpose
The failure card of `read_json(reject_duplicate_keys=True)`. No exception is
caught here; `ValueError` is added so that one `except ValueError` covers every
failure of the content of a JSON file.
"""
