from simplibs.actions import create_action
# Outers
from ...exceptions import SimplibsFileError
from ...logic.operations import backup_file


BackupFile = create_action(
    backup_file,
    main_param="path",
    class_name="BackupFile",
    exception=SimplibsFileError,
)
"""Action wrapping `backup_file` — creates an atomic backup copy next to the file flowing in."""


_DESIGN_NOTES = """
# BackupFile — Action Over `backup_file`

## Purpose
Back up, then overwrite. The action returns the path of the BACKUP, so it does
not chain into a writer; to rewrite the original, use the functions:

    backup_file(path)
    write_text(path, new_text)

## Shape
Main input: `path`. Path in, the BACKUP's `Path` out (not the original). Changes the disk.

## Changes the Disk
This action writes, copies, moves or deletes.
"""
