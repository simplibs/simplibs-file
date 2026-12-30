from .is_byte_count import is_byte_count
from .is_text_collection import is_text_collection
from .is_text_encoding import is_text_encoding


_DESIGN_NOTES = """
# Commons Sub-Package

## Purpose
Checks shared by the annotations and the rules. Not exported from the package root.

## Internal Components Registry

| Component            | Type     | Description                                                       |
| :------------------- | :------- | :---------------------------------------------------------------- |
| `is_byte_count`      | Function | Validates whether a value is a positive integer number of bytes.  |
| `is_text_collection` | Function | Validates whether a value is a collection of texts, not a text.   |
| `is_text_encoding`   | Function | Validates whether a name is a working text encoding in Python.    |
"""
