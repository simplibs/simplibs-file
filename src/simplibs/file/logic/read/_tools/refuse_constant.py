from typing import NoReturn


def refuse_constant(name: str) -> NoReturn:
    """Refuse the non-standard JSON constants (`NaN`, `Infinity`, `-Infinity`).

    Args:
        name: The constant as the parser found it.

    Raises:
        ValueError: Always; `read_json` turns it into its failure card.
    """

    # 1. A plain ValueError, so it is reported like every other unreadable value
    raise ValueError(f"{name} is not valid JSON (pass allow_nan=True to accept it).")


_DESIGN_NOTES = """
# refuse_constant — Strict JSON by Default

The `parse_constant` hook of `json.loads`. Python accepts `NaN` and `Infinity`,
the JSON standard does not.
"""
