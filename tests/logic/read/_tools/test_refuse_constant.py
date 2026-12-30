import pytest

from simplibs.file.logic.read._tools import refuse_constant


@pytest.mark.parametrize("name", ["NaN", "Infinity", "-Infinity"])
def test_refuse_constant_always_raises(name: str) -> None:
    """The message names the constant and the way to accept it."""
    with pytest.raises(ValueError, match="allow_nan"):
        refuse_constant(name)
