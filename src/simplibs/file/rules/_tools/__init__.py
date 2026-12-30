from .read_file_head import read_file_head
from .read_file_size import read_file_size


_DESIGN_NOTES = """
# Rule Tools Sub-Package

## Purpose
The reading steps of the file lenses. They never raise.

## Internal Components Registry

| Component | Type | Description |
| :-------- | :--- | :---------- |
| `read_file_head` | Function | Reads and decodes the beginning of a file, or returns `None`. |
| `read_file_size` | Function | Reads the size of a regular file, or returns `None`. |
"""
