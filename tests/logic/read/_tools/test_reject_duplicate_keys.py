from pathlib import Path

import pytest
from simplibs.exception import ConversionError

from simplibs.file.logic.read._tools import reject_duplicate_keys


def test_reject_duplicate_keys_builds_the_object() -> None:
    """Unique keys give a plain dict in the order of the pairs."""
    result = reject_duplicate_keys([("b", 1), ("a", 2)], Path("x.json"))
    assert list(result.items()) == [("b", 1), ("a", 2)]


def test_reject_duplicate_keys_refuses_a_repeated_key() -> None:
    """The second occurrence raises."""
    with pytest.raises(ConversionError):
        reject_duplicate_keys([("a", 1), ("a", 2)], Path("x.json"))
