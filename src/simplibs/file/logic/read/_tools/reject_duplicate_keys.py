from pathlib import Path
from typing import Any
# Outers
from .._validations import raise_duplicate_key_error


def reject_duplicate_keys(
    pairs: list[tuple[str, Any]],
    path: Path,
) -> dict[str, Any]:
    """Build one JSON object from its pairs, refusing a key that repeats.

    Args:
        pairs: The key/value pairs of one object, in the order of the file.
        path: The file being parsed, named in the failure card.

    Returns:
        The object as a `dict`.
    """

    # 1. Collect the pairs, stopping at the first repeated key
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise_duplicate_key_error(path, key)
        result[key] = value

    return result


_DESIGN_NOTES = """
# reject_duplicate_keys — No Silent Overwrite

The `object_pairs_hook` of `json.loads`, bound to the file path by
`functools.partial`. Each object is checked on its own, so the same key in two
different objects is fine. It is installed only on request: a Python hook makes
parsing slower. The parser passes no position, so the card has no line.
"""
