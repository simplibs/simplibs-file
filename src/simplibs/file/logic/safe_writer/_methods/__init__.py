from .enter_writer import enter_writer
from .exit_writer import exit_writer
from .open_draft import open_draft


_DESIGN_NOTES = """
# SafeFileWriter Methods Sub-Package

## Purpose
The logic behind the methods of `SafeFileWriter`.

## Internal Components Registry

| Component      | Type     | Description                                  |
| :------------- | :------- | :------------------------------------------- |
| `enter_writer` | Function | Checks the target, creates and opens a draft. |
| `exit_writer`  | Function | Commits or discards the draft.               |
| `open_draft`   | Function | Opens the draft in the requested mode.       |
| `_validations` | Folder   | The error raisers of the writer.             |
"""
