from .raise_safe_writer_already_active_error import raise_safe_writer_already_active_error


_DESIGN_NOTES = """
# Safe Writer Raisers Sub-Package

## Purpose
The failure cards raised by the class itself.

## Internal Components Registry

| Component | Type | Description |
| :-------- | :--- | :---------- |
| `raise_safe_writer_already_active_error` | Function | Raises `StateError` when an active writer is entered again. |
"""
