from .decode_bytes import decode_bytes
from .refuse_constant import refuse_constant
from .reject_duplicate_keys import reject_duplicate_keys
from .stream_lines import stream_lines
from .strip_line_ending import strip_line_ending


_DESIGN_NOTES = """
# File Read Internal Helpers Sub-Package

## Purpose
Internal helper routines supporting file reading, decoding, and line streaming
operations.

## Internal Components Registry

| Component          | Type     | Description                                                          |
| :----------------- | :------- | :------------------------------------------------------------------- |
| `decode_bytes`     | Function | Decodes raw bytes into text in memory with error handling.           |
| `refuse_constant`  | Function | Refuses `NaN` and `Infinity` while JSON is parsed.                   |
| `reject_duplicate_keys` | Function | Refuses a repeated key of a JSON object.                        |
| `stream_lines`     | Function | Lazily yields lines of a verified file one at a time.                |
| `strip_line_ending`| Function | Removes exactly one trailing line ending from a line string.         |
"""