import json
from functools import partial
from typing import Any
from simplibs.exception import SimpleException
from simplibs.path import PathLike, normalize_path
from simplibs.validate import validate_call
# Outers
from ...exceptions import SimplibsFileError
from ...annotations import EncodingErrors, EncodingName
# Inners
from .read_text import read_text
from ._tools import refuse_constant, reject_duplicate_keys as reject_repeated_keys
from ._validations import raise_json_decode_error


@validate_call(exception=SimplibsFileError)
def read_json(
    path: PathLike,
    *,
    encoding: EncodingName = "utf-8-sig",
    errors: EncodingErrors = "strict",
    allow_nan: bool = False,
    reject_duplicate_keys: bool = False,
) -> Any:
    """Read a file and parse its content as JSON.

    Args:
        path: The JSON file to read.
        encoding: The text encoding. Defaults to `"utf-8-sig"`, so a BOM
            written by a Windows tool does not break parsing.
        errors: How to treat bytes the encoding cannot decode.
        allow_nan: If False (default), the non-standard `NaN`, `Infinity` and
            `-Infinity` are refused, as `write_json` refuses to write them.
        reject_duplicate_keys: If True, a key repeated within one JSON object
            is refused; otherwise the last value wins.

    Returns:
        The parsed value (dict, list, str, int, float, bool or None).

    Raises:
        NotFoundError, StateError, AccessError: As for `read_bytes`.
        ConversionError: If the bytes are not valid text, or the text is not valid
            JSON, is nested too deeply, holds a number too long to convert, or
            (with `reject_duplicate_keys`) repeats a key.
    """

    # 1. Normalize once — the failure card needs the path
    source = normalize_path(path)

    # 2. Read and decode (BOM-tolerant)
    text = read_text(source, encoding=encoding, errors=errors)

    # 3. Parse; a syntax error becomes a card with line and column
    pairs_hook = partial(reject_repeated_keys, path=source) if reject_duplicate_keys else None
    try:
        return json.loads(
            text,
            parse_constant=None if allow_nan else refuse_constant,
            object_pairs_hook=pairs_hook,
        )
    except SimpleException:
        # The card of a repeated key is a ValueError too and must pass unchanged
        raise
    except (ValueError, RecursionError) as caught_exc:
        raise_json_decode_error(source, caught_exc)


_DESIGN_NOTES = """
# read_json — Parse, With a Position

## Purpose
Reads a JSON file and turns every failure into a card.

## What Is Guarded
* A BOM is tolerated: `json.load` on a plain `utf-8` handle fails on files saved
  by many Windows tools.
* The path must be a regular file.
* Undecodable bytes and OS failures are cards, not bare exceptions.
* A syntax error carries line and column.
* With `reject_duplicate_keys=True` a repeated key is refused instead of the
  last value silently winning.

## Whole Document in Memory
Large JSON is not streamed; that is outside this library's scope.
"""
