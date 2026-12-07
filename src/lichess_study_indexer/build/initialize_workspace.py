#!/usr/bin/env python3

"""
Initialize the workspace.

Creates:
    - workspace directories
    - auth.json (if missing)
      If missing, a template is created and the user is asked to obtain
      an API token and edit the file.

This module prepares a new lichess-study-indexer workspace
for subsequent build and validation scripts.
"""

from lichess_study_indexer.infrastructure.workspace import (
    check_cwd,
    create_workspace_dirs,
    initialize_auth_file,
)


def main() -> None:
    try:
        check_cwd()
        create_workspace_dirs()
        initialize_auth_file()

    except Exception as exc:
        print(f"Error: {exc}")
        raise SystemExit(1) # pylint: disable=raise-missing-from


if __name__ == "__main__":
    main()
